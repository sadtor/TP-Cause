"""Synthetic-only acceptance tests T01-T30 for TP-Cause IO Guard v1.1."""
from __future__ import annotations

import errno
import hashlib
import json
import os
import tempfile
import unittest
import warnings
import zipfile
from pathlib import Path
from unittest import mock
import sys

# Make the src-layout package importable under plain unittest/pytest discovery.
_SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(_SRC))

from tp_cause import io_guard as g


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_spec(data: bytes, **kw) -> g.ExpectedArtifactSpec:
    return g.ExpectedArtifactSpec("synthetic-file", len(data), digest(data), "file", **kw)


def make_zip(path: Path, members: list[tuple[str, bytes]], compression=zipfile.ZIP_DEFLATED) -> bytes:
    with zipfile.ZipFile(path, "w", compression=compression) as zf:
        for name, payload in members:
            zf.writestr(name, payload)
    return path.read_bytes()


def zip_spec(archive: bytes, member_name: str, member: bytes, **kw) -> g.ExpectedArtifactSpec:
    return g.ExpectedArtifactSpec("synthetic-zip", len(archive), digest(archive), "zip",
                                  member_name, len(member), digest(member), **kw)


class TestIOGuardAcceptance(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="tp-cause-io-guard-")
        self.root = Path(self.tmp.name)
        self.repo = self.root / "repo"
        self.repo.mkdir()
        self.external = self.root / "external"
        self.external.mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def put(self, path: Path, data=b"synthetic"):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return path

    def test_T01_explicit_config_resolves(self):
        p = self.put(self.external / "a.bin")
        resolved, record = g.resolve_configured_path(configured_path=p)
        self.assertEqual(resolved, p)
        self.assertEqual(record.status, "SUCCESS")
        self.assertEqual(record.operation, "resolve_configured_path")

    def test_T02_missing_config_fails_without_cwd_fallback(self):
        with self.assertRaises(g.ConfigurationError):
            g.resolve_configured_path()
        with self.assertRaises(g.PathResolutionError):
            g.resolve_configured_path(configured_path="relative-source.zip")

    def test_T03_malformed_json_config_fails(self):
        cfg = self.put(self.external / "bad.json", b"{")
        with self.assertRaises(g.ConfigurationError):
            g.resolve_configured_path(config_file=cfg, config_key="source")

    def test_T04_precedence_is_argument_then_environment_then_json(self):
        arg = self.put(self.external / "arg.bin")
        env = self.put(self.external / "env.bin")
        json_path = self.put(self.external / "json.bin")
        cfg = self.external / "cfg.json"
        cfg.write_text(json.dumps({"source": str(json_path)}), encoding="utf-8")
        with mock.patch.dict(os.environ, {"TP_SOURCE": str(env)}):
            self.assertEqual(g.resolve_configured_path(configured_path=arg, env_var="TP_SOURCE", config_file=cfg, config_key="source")[0], arg)
            self.assertEqual(g.resolve_configured_path(env_var="TP_SOURCE", config_file=cfg, config_key="source")[0], env)
        self.assertEqual(g.resolve_configured_path(config_file=cfg, config_key="source")[0], json_path)

    def test_T05_repository_regular_file_resolves(self):
        p = self.put(self.repo / "data.bin")
        self.assertEqual(g.resolve_configured_path(configured_path=p, repository_root=self.repo)[0], p)

    def test_T06_in_repository_symlink_is_rejected(self):
        target = self.put(self.repo / "real.bin")
        link = self.repo / "link.bin"
        link.symlink_to(target)
        with self.assertRaises(g.SymlinkPolicyError):
            g.resolve_configured_path(configured_path=link, repository_root=self.repo)

    def test_T07_broken_in_repository_symlink_is_rejected(self):
        link = self.repo / "broken.bin"
        link.symlink_to(self.repo / "missing.bin")
        with self.assertRaises(g.SymlinkPolicyError):
            g.resolve_configured_path(configured_path=link, repository_root=self.repo)

    def test_T08_external_symlink_to_regular_file_is_allowed(self):
        target = self.put(self.external / "target.bin")
        link = self.external / "alias.bin"
        link.symlink_to(target)
        resolved, record = g.resolve_configured_path(configured_path=link, repository_root=self.repo)
        self.assertEqual(resolved, target)
        self.assertEqual(record.status, "SUCCESS")
        self.assertEqual(g.verify_file_identity(link, file_spec(b"synthetic"), repository_root=self.repo).observed_sha256,
                         digest(b"synthetic"))

    def test_T09_external_symlink_back_into_repository_is_rejected(self):
        target = self.put(self.repo / "inside.bin")
        link = self.external / "alias.bin"
        link.symlink_to(target)
        with self.assertRaises(g.SymlinkPolicyError):
            g.resolve_configured_path(configured_path=link, repository_root=self.repo)

    def test_T10_non_regular_directory_fifo_and_socket_are_rejected(self):
        spec = g.ExpectedArtifactSpec("nonregular", 1, "0" * 64, "file")
        d = self.external / "directory"
        d.mkdir()
        with self.assertRaises(g.FileTypeError):
            g.verify_file_identity(d, spec)
        if hasattr(os, "mkfifo"):
            fifo = self.external / "pipe"
            os.mkfifo(fifo)
            with self.assertRaises(g.FileTypeError):
                g.verify_file_identity(fifo, spec)
        # Synthetic character-device metadata: no real device node is opened.
        regular = self.put(self.external / "synthetic-device")
        fake_device_stat = os.stat_result((0o020600, 1, 1, 1, 0, 0, 1, 0, 0, 0))
        with mock.patch.object(Path, "lstat", return_value=fake_device_stat):
            with self.assertRaises(g.FileTypeError):
                g.verify_file_identity(regular, spec)
        try:
            import socket
            sock_path = self.external / "unix.sock"
            server = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            server.bind(str(sock_path))
            try:
                with self.assertRaises(g.FileTypeError):
                    g.verify_file_identity(sock_path, spec)
            finally:
                server.close()
        except (AttributeError, OSError):
            self.skipTest("Unix-domain sockets unavailable on this platform")

    def test_T11_exact_file_size_passes(self):
        p = self.put(self.external / "s.bin", b"abc")
        rec = g.verify_file_identity(p, file_spec(b"abc"))
        self.assertEqual(rec.observed_size_bytes, 3)

    def test_T12_file_size_mismatch_fails(self):
        p = self.put(self.external / "s.bin", b"abc")
        spec = g.ExpectedArtifactSpec("x", 4, digest(b"abc"), "file")
        with self.assertRaises(g.FileSizeMismatchError):
            g.verify_file_identity(p, spec)

    def test_T13_exact_sha256_passes(self):
        p = self.put(self.external / "d.bin", b"payload")
        self.assertEqual(g.verify_file_identity(p, file_spec(b"payload")).observed_sha256, digest(b"payload"))

    def test_T14_digest_mismatch_fails(self):
        p = self.put(self.external / "d.bin", b"payload")
        spec = g.ExpectedArtifactSpec("x", 7, "0" * 64, "file")
        with self.assertRaises(g.DigestMismatchError):
            g.verify_file_identity(p, spec)

    def test_T15_read_and_permission_failures_are_typed(self):
        p = self.external / "absent.bin"
        spec = g.ExpectedArtifactSpec("x", 1, "0" * 64, "file")
        with self.assertRaises(g.PathResolutionError) as caught:
            g.verify_file_identity(p, spec)
        self.assertEqual(caught.exception.audit_record.status, "FAILURE")
        existing = self.put(self.external / "denied.bin", b"x")
        with mock.patch.object(g.os, "open", side_effect=PermissionError("synthetic permission denial")):
            with self.assertRaises(g.PathResolutionError):
                g.verify_file_identity(existing, file_spec(b"x"))

    def test_T16_detectable_mutation_during_verification_fails(self):
        p = self.put(self.external / "mut.bin", b"before")
        spec = file_spec(b"before")
        original = g._hash_stream
        def mutate_after_read(fp, chunk_size=1024 * 1024):
            result = original(fp, chunk_size)
            p.write_bytes(b"changed")
            return result
        with mock.patch.object(g, "_hash_stream", side_effect=mutate_after_read):
            with self.assertRaises(g.FileSizeMismatchError):
                g.verify_file_identity(p, spec)

    def test_T17_exact_zip_archive_identity_and_member_pass(self):
        p = self.external / "ok.zip"
        member = b"synthetic csv content\n"
        archive = make_zip(p, [("folder/data.csv", member)])
        data, rec = g.read_verified_zip_member(p, zip_spec(archive, "folder/data.csv", member))
        self.assertEqual(data, member)
        self.assertEqual(rec.member_name, "folder/data.csv")

    def test_T18_archive_identity_mismatch_fails_before_member_access(self):
        p = self.external / "wrong.zip"
        archive = make_zip(p, [("x.txt", b"x")])
        spec = g.ExpectedArtifactSpec("zip", len(archive), "0" * 64, "zip", "x.txt", 1, digest(b"x"))
        with self.assertRaises(g.DigestMismatchError):
            g.read_verified_zip_member(p, spec)

    def test_T19_exact_member_path_required_not_basename(self):
        p = self.external / "path.zip"
        member = b"v"
        archive = make_zip(p, [("dir/data.txt", member)])
        spec = zip_spec(archive, "data.txt", member)
        with self.assertRaises(g.MemberValidationError):
            g.read_verified_zip_member(p, spec)

    def test_T20_missing_and_duplicate_exact_members_fail(self):
        p = self.external / "dup.zip"
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", UserWarning)
            archive = make_zip(p, [("x.txt", b"a"), ("x.txt", b"a")])
        spec = zip_spec(archive, "x.txt", b"a")
        with self.assertRaises(g.MemberValidationError):
            g.read_verified_zip_member(p, spec)
        p2 = self.external / "missing.zip"
        archive2 = make_zip(p2, [("y.txt", b"a")])
        spec2 = zip_spec(archive2, "x.txt", b"a")
        with self.assertRaises(g.MemberValidationError):
            g.read_verified_zip_member(p2, spec2)

    def test_T21_directory_encrypted_symlink_and_nonregular_members_fail(self):
        p = self.external / "dir.zip"
        archive = make_zip(p, [("folder/", b"")])
        spec = g.ExpectedArtifactSpec("z", len(archive), digest(archive), "zip", "folder/", 1, digest(b"x"))
        with self.assertRaises((g.ConfigurationError, g.MemberValidationError)):
            g.read_verified_zip_member(p, spec)
        # Synthetic Unix symlink entry: central-directory mode marks member as a symlink.
        p2 = self.external / "link.zip"
        with zipfile.ZipFile(p2, "w") as zf:
            info = zipfile.ZipInfo("link")
            info.create_system = 3
            info.external_attr = (0o120777 << 16)
            zf.writestr(info, b"target")
        arc = p2.read_bytes()
        sp = zip_spec(arc, "link", b"target")
        with self.assertRaises(g.MemberValidationError):
            g.read_verified_zip_member(p2, sp)
        p_fifo = self.external / "fifo.zip"
        with zipfile.ZipFile(p_fifo, "w") as zf:
            info_fifo = zipfile.ZipInfo("pipe")
            info_fifo.create_system = 3
            info_fifo.external_attr = (0o010600 << 16)
            zf.writestr(info_fifo, b"payload")
        fifo_archive = p_fifo.read_bytes()
        with self.assertRaises(g.MemberValidationError):
            g.read_verified_zip_member(p_fifo, zip_spec(fifo_archive, "pipe", b"payload"))
        # Encryption flag is checked before payload access.
        p3 = self.external / "encrypted-flag.zip"
        arc3 = make_zip(p3, [("secret", b"secret")])
        spec3 = zip_spec(arc3, "secret", b"secret")
        original = zipfile.ZipFile.infolist
        def encrypted_infos(zf):
            infos = original(zf)
            infos[0].flag_bits |= 0x1
            return infos
        with mock.patch.object(zipfile.ZipFile, "infolist", encrypted_infos):
            with self.assertRaises(g.MemberValidationError):
                g.read_verified_zip_member(p3, spec3)

    def test_T22_member_expected_size_mismatch_fails(self):
        p = self.external / "size.zip"
        archive = make_zip(p, [("x", b"abc")])
        spec = g.ExpectedArtifactSpec("z", len(archive), digest(archive), "zip", "x", 4, digest(b"abc"))
        with self.assertRaises(g.FileSizeMismatchError):
            g.read_verified_zip_member(p, spec)

    def test_T23_member_above_default_64_mib_cap_fails_before_read(self):
        p = self.external / "cap.zip"
        archive = make_zip(p, [("x", b"a")])
        spec = g.ExpectedArtifactSpec("synthetic-zip", len(archive), digest(archive), "zip",
                                      "x", 64 * 1024 * 1024 + 1, digest(b"a"))
        original = zipfile.ZipFile.infolist
        def oversized(zf):
            infos = original(zf)
            infos[0].file_size = 64 * 1024 * 1024 + 1
            return infos
        with mock.patch.object(zipfile.ZipFile, "infolist", oversized):
            with self.assertRaises(g.MemberValidationError):
                g.read_verified_zip_member(p, spec)

    def test_T24_member_compression_ratio_uses_zipinfo_sizes(self):
        p = self.external / "ratio.zip"
        member = b"0" * 10000
        archive = make_zip(p, [("zeros", member)])
        spec = zip_spec(archive, "zeros", member)
        with self.assertRaises(g.MemberValidationError):
            g.read_verified_zip_member(p, spec)

    def test_T25_member_digest_mismatch_fails(self):
        p = self.external / "hash.zip"
        archive = make_zip(p, [("x", b"actual")])
        spec = g.ExpectedArtifactSpec("z", len(archive), digest(archive), "zip", "x", 6, digest(b"other"))
        with self.assertRaises(g.DigestMismatchError):
            g.read_verified_zip_member(p, spec)

    def test_T26_member_read_is_in_memory_without_extraction(self):
        p = self.external / "memory.zip"
        member = b"only in memory"
        archive = make_zip(p, [("nested/data.txt", member)])
        before = set(self.external.rglob("*"))
        data, _ = g.read_verified_zip_member(p, zip_spec(archive, "nested/data.txt", member))
        self.assertEqual(data, member)
        self.assertEqual(set(self.external.rglob("*")), before)

    def test_T27_destination_outside_allowed_root_fails(self):
        allowed = self.external / "allowed"
        allowed.mkdir()
        outside = self.external / "outside.bin"
        with self.assertRaises(g.ConfigurationError):
            g.safe_write_output(outside, b"x", allowed_output_root=allowed)
        with self.assertRaises(g.ProtectedPathError):
            g.safe_write_output(outside, b"x", allowed_output_root=allowed, repository_root=self.repo)

    def test_T28_protected_repository_output_path_fails(self):
        protected = self.repo / "docs"
        protected.mkdir()
        with self.assertRaises(g.ProtectedPathError):
            g.safe_write_output(protected / "out.bin", b"x", allowed_output_root=self.repo, repository_root=self.repo)

    def test_T29_existing_destination_is_never_overwritten(self):
        allowed = self.external / "out"
        allowed.mkdir()
        dest = self.put(allowed / "existing.bin", b"old")
        with self.assertRaises(g.OutputExistsError):
            g.safe_write_output(dest, b"new", allowed_output_root=allowed, repository_root=self.repo)
        self.assertEqual(dest.read_bytes(), b"old")

        # Primary-strategy race: a competing writer wins before link publication.
        real_link = getattr(os, "link", None)
        if callable(real_link):
            raced = allowed / "raced-link.bin"
            def create_racer_then_link(src, dst):
                Path(dst).write_bytes(b"racer")
                return real_link(src, dst)
            with mock.patch.object(g.os, "link", side_effect=create_racer_then_link):
                with self.assertRaises(g.OutputExistsError):
                    g.safe_write_output(raced, b"guard", allowed_output_root=allowed, repository_root=self.repo)
            self.assertEqual(raced.read_bytes(), b"racer")

        # Secondary-strategy race: O_EXCL must reject a destination created at open time.
        raced_exclusive = allowed / "raced-exclusive.bin"
        real_open = g.os.open
        def create_racer_then_exclusive_open(path, flags, *args, **kwargs):
            if Path(path) == raced_exclusive and flags & os.O_EXCL:
                raced_exclusive.write_bytes(b"racer")
            return real_open(path, flags, *args, **kwargs)
        with mock.patch.object(g.os, "link", None, create=True):
            with mock.patch.object(g.os, "open", side_effect=create_racer_then_exclusive_open):
                with self.assertRaises(g.OutputExistsError):
                    g.safe_write_output(raced_exclusive, b"guard", allowed_output_root=allowed, repository_root=self.repo)
        self.assertEqual(raced_exclusive.read_bytes(), b"racer")

        with self.assertRaises(g.ConfigurationError):
            g.safe_write_output(allowed / "other.bin", b"new", allowed_output_root=allowed,
                                allow_overwrite=True, repository_root=self.repo)

    def test_T30_both_publication_strategies_and_fail_closed_boundaries(self):
        allowed = self.external / "out"
        allowed.mkdir()

        # Primary strategy publishes a complete file before exposing its final path.
        if callable(getattr(os, "link", None)):
            dest = allowed / "hard-link.bin"
            rec = g.safe_write_output(dest, b"complete", allowed_output_root=allowed, repository_root=self.repo)
            self.assertEqual(dest.read_bytes(), b"complete")
            self.assertEqual(rec.observed_sha256, digest(b"complete"))
            self.assertEqual(rec.details["publication_method"], "hard_link_no_replace")

        # Missing os.link selects O_EXCL creation and records its weaker reader-visibility semantics.
        fallback = allowed / "exclusive.bin"
        with mock.patch.object(g.os, "link", None, create=True):
            rec = g.safe_write_output(fallback, b"exclusive", allowed_output_root=allowed, repository_root=self.repo)
        self.assertEqual(fallback.read_bytes(), b"exclusive")
        self.assertEqual(rec.details["publication_method"], "posix_exclusive_create")

        # ENOTSUP is an explicit unsupported-operation signal and may select the secondary strategy.
        unsupported_link = allowed / "unsupported-link.bin"
        with mock.patch.object(g.os, "link", side_effect=OSError(errno.ENOTSUP, "unsupported"), create=True):
            rec = g.safe_write_output(unsupported_link, b"fallback", allowed_output_root=allowed, repository_root=self.repo)
        self.assertEqual(unsupported_link.read_bytes(), b"fallback")
        self.assertEqual(rec.details["publication_method"], "posix_exclusive_create")

        # EPERM is not assumed to mean unsupported; do not silently change strategy.
        denied_link = allowed / "permission-denied.bin"
        with mock.patch.object(g.os, "link", side_effect=PermissionError(errno.EPERM, "permission denied"), create=True):
            with self.assertRaises(g.AtomicWriteError):
                g.safe_write_output(denied_link, b"x", allowed_output_root=allowed, repository_root=self.repo)
        self.assertFalse(denied_link.exists())

        # If O_NOFOLLOW is missing/unsupported, the secondary strategy fails closed.
        nofollow_missing = allowed / "missing-nofollow.bin"
        with mock.patch.object(g.os, "link", None, create=True):
            with mock.patch.object(g.os, "O_NOFOLLOW", None, create=True):
                with self.assertRaises(g.AtomicWriteError):
                    g.safe_write_output(nofollow_missing, b"x", allowed_output_root=allowed, repository_root=self.repo)
        self.assertFalse(nofollow_missing.exists())

        nofollow_unsupported = allowed / "unsupported-nofollow.bin"
        real_open = g.os.open
        def reject_nofollow(path, flags, *args, **kwargs):
            if Path(path) == nofollow_unsupported and flags & getattr(os, "O_NOFOLLOW", 0):
                raise OSError(errno.EINVAL, "O_NOFOLLOW unsupported")
            return real_open(path, flags, *args, **kwargs)
        with mock.patch.object(g.os, "link", None, create=True):
            with mock.patch.object(g.os, "open", side_effect=reject_nofollow):
                with self.assertRaises(g.AtomicWriteError):
                    g.safe_write_output(nofollow_unsupported, b"x", allowed_output_root=allowed, repository_root=self.repo)
        self.assertFalse(nofollow_unsupported.exists())

        # A failed write removes only the file still identified by the open descriptor.
        failed_write = allowed / "failed-write.bin"
        with mock.patch.object(g.os, "link", None, create=True):
            with mock.patch.object(g.os, "write", side_effect=OSError(errno.EIO, "synthetic write failure")):
                with self.assertRaises(g.AtomicWriteError):
                    g.safe_write_output(failed_write, b"x", allowed_output_root=allowed, repository_root=self.repo)
        self.assertFalse(failed_write.exists())

        # If another process replaces the created path before cleanup, preserve that replacement.
        replaced = allowed / "replaced-during-cleanup.bin"
        def replace_then_fail(fd, payload):
            replaced.unlink()
            replaced.write_bytes(b"other-process")
            raise OSError(errno.EIO, "synthetic write failure after replacement")
        with mock.patch.object(g.os, "link", None, create=True):
            with mock.patch.object(g.os, "write", side_effect=replace_then_fail):
                with self.assertRaises(g.AtomicWriteError):
                    g.safe_write_output(replaced, b"x", allowed_output_root=allowed, repository_root=self.repo)
        self.assertEqual(replaced.read_bytes(), b"other-process")
        with mock.patch.object(g.os, "link", None, create=True):
            with mock.patch.object(g.os, "O_EXCL", None):
                with self.assertRaises(g.AtomicWriteError):
                    g.safe_write_output(allowed / "missing-excl.bin", b"x", allowed_output_root=allowed, repository_root=self.repo)


    def test_T31_output_directory_created_exclusively_outside_repository(self):
        target = self.external / "new-run" / "nested-output"
        created, record = g.create_output_directory(target, repository_root=self.repo)
        self.assertEqual(created, target)
        self.assertTrue(created.is_dir())
        self.assertEqual(record.operation, "create_output_directory")
        if os.name == "posix":
            self.assertEqual(created.stat().st_mode & 0o777, 0o700)
        with self.assertRaises(g.OutputExistsError):
            g.create_output_directory(target, repository_root=self.repo)

    def test_T32_output_directory_rejects_repository_paths(self):
        with self.assertRaises(g.ProtectedPathError):
            g.create_output_directory(self.repo / "generated-output", repository_root=self.repo)

    def test_T33_output_directory_rejects_symlink_components(self):
        real_parent = self.external / "real-parent"
        real_parent.mkdir()
        link_parent = self.external / "linked-parent"
        link_parent.symlink_to(real_parent, target_is_directory=True)
        with self.assertRaises(g.SymlinkPolicyError):
            g.create_output_directory(link_parent / "run-output", repository_root=self.repo)
        self.assertFalse((real_parent / "run-output").exists())

    def test_T34_output_directory_rejects_symlink_final_destination(self):
        real = self.external / "real-output"
        real.mkdir()
        link = self.external / "linked-output"
        link.symlink_to(real, target_is_directory=True)
        with self.assertRaises(g.SymlinkPolicyError):
            g.create_output_directory(link, repository_root=self.repo)
        self.assertTrue(real.is_dir())


if __name__ == "__main__":
    unittest.main(verbosity=2)
