"""Fail-closed, standard-library-only I/O boundary for TP-Cause Layer 2."""
from __future__ import annotations

import functools
import hashlib
import json
import math
import os
import stat
import tempfile
import zipfile
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal


class IOGuardError(Exception):
    """Base class for typed I/O guard failures, with attached failure audit."""
    def __init__(self, message: str, audit_record: "IOAuditRecord | None" = None):
        super().__init__(message)
        self.audit_record = audit_record


class ConfigurationError(IOGuardError): pass
class PathResolutionError(IOGuardError): pass
class SymlinkPolicyError(PathResolutionError): pass
class FileTypeError(IOGuardError): pass
class FileSizeMismatchError(IOGuardError): pass
class DigestMismatchError(IOGuardError): pass
class ArchiveValidationError(IOGuardError): pass
class MemberValidationError(IOGuardError): pass
class ProtectedPathError(IOGuardError): pass
class OutputExistsError(IOGuardError): pass
class AtomicWriteError(IOGuardError): pass


@dataclass(frozen=True)
class ExpectedArtifactSpec:
    artifact_name: str
    expected_size_bytes: int
    expected_sha256: str
    expected_kind: Literal["file", "zip"]
    member_name: str | None = None
    member_size_bytes: int | None = None
    member_sha256: str | None = None
    max_member_size_bytes: int = 64 * 1024 * 1024
    max_compression_ratio: float = 25.0

    def __post_init__(self) -> None:
        if not isinstance(self.artifact_name, str) or not self.artifact_name.strip():
            raise ConfigurationError("artifact_name must be a non-empty string")
        for name, value in (("expected_size_bytes", self.expected_size_bytes),):
            if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
                raise ConfigurationError(f"{name} must be a positive integer")
        if self.expected_kind not in ("file", "zip"):
            raise ConfigurationError("expected_kind must be 'file' or 'zip'")
        object.__setattr__(self, "expected_sha256", _normalize_digest(self.expected_sha256, "expected_sha256"))
        member_values = (self.member_name, self.member_size_bytes, self.member_sha256)
        if any(v is not None for v in member_values) and not all(v is not None for v in member_values):
            raise ConfigurationError("member_name, member_size_bytes, and member_sha256 are all-or-none")
        if self.member_name is not None:
            if self.expected_kind != "zip":
                raise ConfigurationError("ZIP member fields require expected_kind='zip'")
            if not isinstance(self.member_name, str) or not self.member_name:
                raise ConfigurationError("member_name must be an exact non-directory ZIP member path")
            if isinstance(self.member_size_bytes, bool) or not isinstance(self.member_size_bytes, int) or self.member_size_bytes <= 0:
                raise ConfigurationError("member_size_bytes must be a positive integer")
            object.__setattr__(self, "member_sha256", _normalize_digest(self.member_sha256, "member_sha256"))
        if isinstance(self.max_member_size_bytes, bool) or not isinstance(self.max_member_size_bytes, int) or self.max_member_size_bytes <= 0:
            raise ConfigurationError("max_member_size_bytes must be a positive integer")
        if isinstance(self.max_compression_ratio, bool) or not isinstance(self.max_compression_ratio, (int, float)) or not math.isfinite(self.max_compression_ratio) or self.max_compression_ratio <= 0:
            raise ConfigurationError("max_compression_ratio must be positive and finite")


@dataclass(frozen=True)
class IOAuditRecord:
    operation: str
    artifact_name: str
    configured_path: str | None
    resolved_path: str | None
    member_name: str | None
    observed_size_bytes: int | None
    observed_sha256: str | None
    status: str
    timestamp_utc: str
    details: str = ""


def _normalize_digest(value: str, field: str) -> str:
    if not isinstance(value, str) or len(value) != 64 or any(c not in "0123456789abcdefABCDEF" for c in value):
        raise ConfigurationError(f"{field} must be exactly 64 hexadecimal characters")
    return value.lower()


def _audit(operation: str, artifact_name: str, configured: Path | None, resolved: Path | None,
           member: str | None = None, size: int | None = None, digest: str | None = None,
           status: str = "SUCCESS", details: str = "") -> IOAuditRecord:
    return IOAuditRecord(operation, artifact_name, str(configured) if configured is not None else None,
                         str(resolved) if resolved is not None else None, member, size, digest,
                         status, datetime.now(timezone.utc).isoformat(), details)


def _attach_failure_audit(func):
    """Attach a structured failure record to typed exceptions without masking them."""
    @functools.wraps(func)
    def wrapped(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except IOGuardError as exc:
            if exc.audit_record is None:
                spec = kwargs.get("spec")
                if spec is None and len(args) > 1 and isinstance(args[1], ExpectedArtifactSpec):
                    spec = args[1]
                path_value = (kwargs.get("configured_path") or kwargs.get("path") or
                              kwargs.get("destination_path"))
                if path_value is None and kwargs.get("env_var"):
                    path_value = os.environ.get(kwargs["env_var"])
                if path_value is None and args:
                    path_value = args[0]
                try:
                    configured = Path(path_value) if path_value is not None else None
                except (TypeError, ValueError):
                    configured = None
                artifact = spec.artifact_name if spec is not None else (configured.name if configured is not None else func.__name__)
                operation = func.__name__
                exc.audit_record = _audit(operation, artifact, configured, None,
                                           member=spec.member_name if spec is not None else None,
                                           status="FAILURE", details=type(exc).__name__)
            raise
    return wrapped


def _inside(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


def _reject_repo_symlink_components(path: Path, root: Path) -> None:
    try:
        rel = path.relative_to(root)
    except ValueError:
        return
    cursor = root
    for part in rel.parts:
        cursor = cursor / part
        try:
            mode = cursor.lstat().st_mode
        except FileNotFoundError:
            continue
        except OSError as exc:
            raise PathResolutionError(f"cannot inspect path component: {cursor}") from exc
        if stat.S_ISLNK(mode):
            raise SymlinkPolicyError(f"symbolic-link component prohibited inside repository: {cursor}")


def _resolve_path(path_value: str | os.PathLike[str], repository_root: str | os.PathLike[str] | None) -> tuple[Path, Path]:
    try:
        configured = Path(path_value).expanduser()
    except (TypeError, ValueError) as exc:
        raise PathResolutionError("configured path is invalid") from exc
    if not configured.is_absolute():
        raise PathResolutionError("configured paths must be absolute; CWD fallback is prohibited")
    repo = None
    if repository_root is not None:
        repo_raw = Path(repository_root).expanduser()
        if not repo_raw.is_absolute():
            raise ConfigurationError("repository_root must be absolute")
        try:
            repo = repo_raw.resolve(strict=True)
        except OSError as exc:
            raise ConfigurationError("repository_root cannot be resolved") from exc
        if not repo.is_dir():
            raise ConfigurationError("repository_root must be a directory")
        _reject_repo_symlink_components(configured, repo)
    try:
        resolved = configured.resolve(strict=True)
    except FileNotFoundError as exc:
        # Distinguish broken symlinks from absent targets when under repository root.
        if repo is not None and _inside(configured, repo):
            try:
                _reject_repo_symlink_components(configured, repo)
            except SymlinkPolicyError:
                raise
        raise PathResolutionError(f"configured path does not exist: {configured}") from exc
    except OSError as exc:
        raise PathResolutionError(f"configured path cannot be resolved: {configured}") from exc
    if repo is not None and _inside(resolved, repo) is False and _inside(configured, repo):
        # A repository path must not escape via resolution.
        raise SymlinkPolicyError("repository path resolves outside repository")
    if repo is not None and _inside(resolved, repo) and not _inside(configured, repo):
        raise SymlinkPolicyError("external path resolves back into repository")
    return configured, resolved


@_attach_failure_audit
def resolve_configured_path(*, configured_path: str | os.PathLike[str] | None = None,
                            env_var: str | None = None,
                            config_file: str | os.PathLike[str] | None = None,
                            config_key: str | None = None,
                            repository_root: str | os.PathLike[str] | None = None) -> tuple[Path, IOAuditRecord]:
    """Resolve a configured path and return it with its structured audit record."""
    if env_var is not None and (not isinstance(env_var, str) or not env_var.strip()):
        raise ConfigurationError("env_var must be a non-empty environment-variable name")
    if config_key is not None and (not isinstance(config_key, str) or not config_key.strip()):
        raise ConfigurationError("config_key must be a non-empty string")
    selected = configured_path
    if selected is None and env_var:
        env_value = os.environ.get(env_var)
        if env_value:
            selected = env_value
    if selected is None and config_file is not None:
        if not config_key:
            raise ConfigurationError("config_key is required with config_file")
        try:
            config_path = Path(config_file).expanduser()
        except (TypeError, ValueError) as exc:
            raise ConfigurationError("config_file path is invalid") from exc
        if not config_path.is_absolute():
            raise ConfigurationError("config_file must be absolute")
        if repository_root is not None:
            try:
                repo = Path(repository_root).expanduser().resolve(strict=True)
                config_resolved = config_path.resolve(strict=True)
            except OSError as exc:
                raise ConfigurationError("repository_root or JSON config file cannot be resolved") from exc
            try:
                config_resolved.relative_to(repo)
            except ValueError:
                pass
            else:
                raise ConfigurationError("JSON configuration file must be outside repository")
        try:
            payload = json.loads(config_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise ConfigurationError("cannot read valid JSON configuration") from exc
        if not isinstance(payload, dict) or not isinstance(payload.get(config_key), str) or not payload[config_key].strip():
            raise ConfigurationError("configured JSON key must contain a non-empty path string")
        selected = payload[config_key]
    if selected is None:
        raise ConfigurationError("no explicit path, environment value, or JSON config value supplied")
    configured, resolved = _resolve_path(selected, repository_root)
    record = _audit("resolve_configured_path", "configured-path", configured, resolved,
                    details="path resolved; file identity verification remains a separate operation")
    return resolved, record


def _open_regular_readonly(path: Path, expected_size: int | None = None):
    """Open a regular file without blocking on FIFOs or following a final symlink."""
    try:
        pre = path.lstat()
    except OSError as exc:
        raise PathResolutionError("cannot inspect resolved file before opening") from exc
    if not stat.S_ISREG(pre.st_mode):
        raise FileTypeError("resolved target is not a regular file")
    flags = os.O_RDONLY | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_NOFOLLOW", 0)
    try:
        fd = os.open(path, flags)
    except OSError as exc:
        raise PathResolutionError("cannot open resolved file read-only") from exc
    try:
        fp = os.fdopen(fd, "rb")
    except OSError as exc:
        os.close(fd)
        raise PathResolutionError("cannot wrap opened file descriptor") from exc
    try:
        _check_regular_fd(fp, expected_size)
    except Exception:
        fp.close()
        raise
    return fp


def _check_regular_fd(fp, expected_size: int | None = None):
    try:
        before = os.fstat(fp.fileno())
    except OSError as exc:
        raise FileTypeError("cannot inspect opened file descriptor") from exc
    if not stat.S_ISREG(before.st_mode):
        raise FileTypeError("opened object is not a regular file")
    if expected_size is not None and before.st_size != expected_size:
        raise FileSizeMismatchError(f"expected {expected_size} bytes, observed {before.st_size}")
    return before


def _same_observable_file(before, after) -> bool:
    return (before.st_dev, before.st_ino, before.st_mode, before.st_size, before.st_mtime_ns, before.st_ctime_ns) == \
           (after.st_dev, after.st_ino, after.st_mode, after.st_size, after.st_mtime_ns, after.st_ctime_ns)


def _hash_stream(fp, chunk_size: int = 1024 * 1024) -> tuple[int, str]:
    h = hashlib.sha256()
    total = 0
    while True:
        block = fp.read(chunk_size)
        if not block:
            break
        total += len(block)
        h.update(block)
    return total, h.hexdigest()


@_attach_failure_audit
def verify_file_identity(path: str | os.PathLike[str], spec: ExpectedArtifactSpec, *,
                         repository_root: str | os.PathLike[str] | None = None) -> IOAuditRecord:
    configured, resolved = _resolve_path(path, repository_root)
    try:
        with _open_regular_readonly(resolved, spec.expected_size_bytes) as fp:
            before = os.fstat(fp.fileno())
            size, digest = _hash_stream(fp)
            after = os.fstat(fp.fileno())
    except IOGuardError:
        raise
    except OSError as exc:
        raise PathResolutionError("file read failed") from exc
    if not _same_observable_file(before, after) or size != before.st_size:
        raise FileSizeMismatchError("file metadata changed during identity verification")
    if size != spec.expected_size_bytes:
        raise FileSizeMismatchError(f"expected {spec.expected_size_bytes} bytes, observed {size}")
    if digest != spec.expected_sha256:
        raise DigestMismatchError("SHA-256 does not match expected artifact identity")
    return _audit("verify_file_identity", spec.artifact_name, configured, resolved, size=size, digest=digest)


def _validate_zip_info(info: zipfile.ZipInfo) -> None:
    if info.is_dir() or info.filename.endswith("/"):
        raise MemberValidationError("ZIP directory entries are not readable members")
    if info.flag_bits & 0x1:
        raise MemberValidationError("encrypted ZIP members are prohibited")
    mode = (info.external_attr >> 16) & 0xFFFF
    if mode and (stat.S_ISLNK(mode) or not (stat.S_ISREG(mode) or stat.S_IFMT(mode) == 0)):
        raise MemberValidationError("ZIP member is a symlink or non-regular object")


@_attach_failure_audit
def read_verified_zip_member(path: str | os.PathLike[str], spec: ExpectedArtifactSpec, *,
                             repository_root: str | os.PathLike[str] | None = None) -> tuple[bytes, IOAuditRecord]:
    if spec.expected_kind != "zip" or spec.member_name is None:
        raise ConfigurationError("ZIP member read requires a ZIP spec with exact member tuple")
    configured, resolved = _resolve_path(path, repository_root)
    try:
        with _open_regular_readonly(resolved, spec.expected_size_bytes) as fp:
            before = os.fstat(fp.fileno())
            archive_size, archive_digest = _hash_stream(fp)
            if archive_size != spec.expected_size_bytes:
                raise FileSizeMismatchError("ZIP archive size mismatch")
            if archive_digest != spec.expected_sha256:
                raise DigestMismatchError("ZIP archive SHA-256 mismatch")
            fp.seek(0)
            try:
                with zipfile.ZipFile(fp, mode="r") as zf:
                    matches = [i for i in zf.infolist() if i.filename == spec.member_name]
                    if len(matches) != 1:
                        raise MemberValidationError("exact ZIP member must occur exactly once")
                    info = matches[0]
                    _validate_zip_info(info)
                    if info.file_size != spec.member_size_bytes:
                        raise FileSizeMismatchError("ZIP member expected-size mismatch")
                    if info.file_size > spec.max_member_size_bytes:
                        raise MemberValidationError("ZIP member exceeds configured maximum size")
                    if info.compress_size == 0 and info.file_size > 0:
                        raise MemberValidationError("invalid zero compressed size")
                    ratio = (info.file_size / info.compress_size) if info.compress_size else 1.0
                    if ratio > spec.max_compression_ratio:
                        raise MemberValidationError("ZIP member compression ratio exceeds limit")
                    h = hashlib.sha256()
                    chunks: list[bytes] = []
                    total = 0
                    with zf.open(info, "r") as member:
                        while True:
                            block = member.read(min(1024 * 1024, spec.max_member_size_bytes - total + 1))
                            if not block:
                                break
                            total += len(block)
                            if total > spec.max_member_size_bytes or total > spec.member_size_bytes:
                                raise MemberValidationError("ZIP member exceeded size limit while streaming")
                            h.update(block)
                            chunks.append(block)
                    data = b"".join(chunks)
                    digest = h.hexdigest()
                    if total != spec.member_size_bytes:
                        raise FileSizeMismatchError("ZIP member byte count mismatch")
                    if digest != spec.member_sha256:
                        raise DigestMismatchError("ZIP member SHA-256 mismatch")
            except (zipfile.BadZipFile, RuntimeError, EOFError, NotImplementedError) as exc:
                raise ArchiveValidationError("ZIP archive/member validation failed") from exc
            after = os.fstat(fp.fileno())
    except IOGuardError:
        raise
    except OSError as exc:
        raise PathResolutionError("ZIP archive read failed") from exc
    if not _same_observable_file(before, after):
        raise ArchiveValidationError("ZIP archive metadata changed during member read")
    record = _audit("read_verified_zip_member", spec.artifact_name, configured, resolved,
                    member=spec.member_name, size=len(data), digest=digest)
    return data, record


@_attach_failure_audit
def safe_write_output(destination_path: str | os.PathLike[str], data: bytes, *,
                      allowed_output_root: str | os.PathLike[str],
                      allow_overwrite: bool = False,
                      repository_root: str | os.PathLike[str] | None = None) -> IOAuditRecord:
    if not isinstance(data, bytes):
        raise ConfigurationError("data must be bytes")
    if allow_overwrite:
        raise ConfigurationError("overwrite is not authorized by IO Guard Contract v1.0")
    if repository_root is None:
        raise ConfigurationError("repository_root is mandatory for protected-path enforcement")
    try:
        root_raw = Path(allowed_output_root).expanduser()
        dest_raw = Path(destination_path).expanduser()
    except (TypeError, ValueError) as exc:
        raise ConfigurationError("output root or destination path is invalid") from exc
    if not root_raw.is_absolute() or not dest_raw.is_absolute():
        raise ConfigurationError("output root and destination must be absolute")
    try:
        root = root_raw.resolve(strict=True)
    except OSError as exc:
        raise PathResolutionError("allowed_output_root must exist") from exc
    if not root.is_dir():
        raise ConfigurationError("allowed_output_root must be a directory")
    # Reject symlinks in destination path components, regardless of repository location.
    cursor = Path(dest_raw.anchor)
    for part in dest_raw.parts[1:]:
        cursor = cursor / part
        try:
            if stat.S_ISLNK(cursor.lstat().st_mode):
                raise SymlinkPolicyError("symlink in output destination path")
        except FileNotFoundError:
            continue
        except OSError as exc:
            raise PathResolutionError("cannot inspect output path") from exc
    try:
        parent = dest_raw.parent.resolve(strict=True)
    except OSError as exc:
        raise PathResolutionError("destination parent cannot be resolved") from exc
    dest = parent / dest_raw.name
    if not _inside(dest, root) or dest == root:
        raise ProtectedPathError("destination must be strictly beneath allowed_output_root")
    # The repository root is mandatory: protected-path checks must never depend on CWD inference.
    try:
        repo_raw = Path(repository_root).expanduser()
        if not repo_raw.is_absolute():
            raise ConfigurationError("repository_root must be absolute")
        repo = repo_raw.resolve(strict=True)
    except (OSError, TypeError, ValueError) as exc:
        if isinstance(exc, ConfigurationError):
            raise
        raise ConfigurationError("repository_root cannot be resolved") from exc
    if not repo.is_dir():
        raise ConfigurationError("repository_root must be a directory")
    if _inside(dest, repo):
        rel = dest.relative_to(repo)
        if rel.parts and rel.parts[0] in {"01_Raw_Data", "02_Batch_Inputs", "05_Scripts", "docs"}:
            raise ProtectedPathError("destination is within a protected repository path")
        raise ProtectedPathError("repository-internal output is prohibited")
    if not dest.parent.is_dir():
        raise PathResolutionError("destination parent must already exist")
    if dest.exists():
        raise OutputExistsError("destination already exists; overwrite is prohibited")
    fd = None
    temp_name = None
    try:
        fd, temp_name = tempfile.mkstemp(prefix=".tp-cause-", suffix=".tmp", dir=str(dest.parent))
        with os.fdopen(fd, "wb") as fp:
            fd = None
            fp.write(data)
            fp.flush()
            os.fsync(fp.fileno())
        try:
            os.link(temp_name, dest)
        except FileExistsError as exc:
            raise OutputExistsError("destination appeared before atomic publication") from exc
        except OSError as exc:
            raise AtomicWriteError("filesystem does not support required atomic no-replace hard link") from exc
        os.unlink(temp_name)
        temp_name = None
        # Audit the object actually published at the destination, not the temporary input.
        nofollow = getattr(os, "O_NOFOLLOW", 0)
        published_fd = os.open(dest, os.O_RDONLY | nofollow)
        try:
            published_stat = os.fstat(published_fd)
            if not stat.S_ISREG(published_stat.st_mode) or published_stat.st_size != len(data):
                raise AtomicWriteError("published output identity does not match expected regular file")
            with os.fdopen(published_fd, "rb") as published_fp:
                published_fd = -1
                published_size, published_digest = _hash_stream(published_fp)
            if published_size != len(data) or published_digest != hashlib.sha256(data).hexdigest():
                raise AtomicWriteError("published output content verification failed")
        finally:
            if published_fd >= 0:
                os.close(published_fd)
        try:
            dir_fd = os.open(dest.parent, os.O_RDONLY)
            try:
                os.fsync(dir_fd)
            finally:
                os.close(dir_fd)
        except OSError:
            # File publication already succeeded; directory fsync is best-effort on platforms that reject it.
            pass
    except IOGuardError:
        raise
    except OSError as exc:
        raise AtomicWriteError("atomic output publication failed") from exc
    finally:
        if fd is not None:
            os.close(fd)
        if temp_name is not None:
            try:
                os.unlink(temp_name)
            except OSError:
                pass
    digest = hashlib.sha256(data).hexdigest()
    return _audit("safe_write_output", dest.name, dest_raw, dest, size=len(data), digest=digest)
