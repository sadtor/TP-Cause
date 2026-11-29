"""Synthetic-only tests for the Primary Set A validator registry."""
from pathlib import Path
import sys
import unittest

# Make repository-root unittest discovery independent of an external PYTHONPATH.
_REPOSITORY_SRC = str(Path(__file__).resolve().parents[1] / "src")
if _REPOSITORY_SRC not in sys.path:
    sys.path.insert(0, _REPOSITORY_SRC)

from tp_cause.primary_set_a_validators import (
    PRIMARY_SET_A,
    USPS_PUBLICATION_28_CODES,
    USPS_REFERENCE_URL,
    USPS_REFERENCE_SNAPSHOT_DATE,
    VALIDATOR_REGISTRY,
    ValidatorReadinessError,
    export_production_validators,
    offshore_county_name_printable,
)
from tp_cause.mdm_builder import classify_missingness


class RegistryStructureTests(unittest.TestCase):
    def test_exact_locked_field_order_and_readiness_distribution(self):
        self.assertEqual(tuple(VALIDATOR_REGISTRY), PRIMARY_SET_A)
        self.assertEqual(len(PRIMARY_SET_A), 33)
        states = [spec.readiness for spec in VALIDATOR_REGISTRY.values()]
        self.assertEqual(states.count("READY_FOR_IMPLEMENTATION"), 13)
        self.assertEqual(states.count("DESIGN_CANDIDATE"), 16)
        self.assertEqual(states.count("BLOCKED"), 4)
        self.assertEqual(states.count("EXCLUDED"), 0)

    def test_required_metadata_are_separate_and_readiness_is_closed(self):
        allowed = {
            "READY_FOR_IMPLEMENTATION", "DESIGN_CANDIDATE", "BLOCKED", "EXCLUDED"
        }
        for spec in VALIDATOR_REGISTRY.values():
            self.assertIn(spec.readiness, allowed)
            self.assertTrue(spec.rule_type)
            self.assertIsInstance(spec.dependency, str)
            self.assertTrue(spec.evidence_status)

    def test_all_tier_three_fields_are_blocked_without_boolean_stubs(self):
        blocked = {
            "CROSSING_100_FEET", "RAILROAD_TYPE", "ROAD_TYPE", "OFF_ACCIDENT_ORIGIN"
        }
        self.assertEqual(
            {name for name, spec in VALIDATOR_REGISTRY.items()
             if spec.readiness == "BLOCKED"},
            blocked,
        )
        for name in blocked:
            self.assertIsNone(VALIDATOR_REGISTRY[name].validator)

    def test_strict_mdm_export_fails_closed_for_current_readiness(self):
        with self.assertRaises(ValidatorReadinessError):
            export_production_validators()

    def test_candidate_tests_do_not_promote_readiness(self):
        before = tuple(spec.readiness for spec in VALIDATOR_REGISTRY.values())
        # Exercise candidate validators with synthetic values only.
        self.assertTrue(VALIDATOR_REGISTRY["FEDERAL"].validator("YES"))
        self.assertTrue(VALIDATOR_REGISTRY["MOP_PSIG"].validator("12.50"))
        after = tuple(spec.readiness for spec in VALIDATOR_REGISTRY.values())
        self.assertEqual(after, before)
        self.assertEqual(after.count("READY_FOR_IMPLEMENTATION"), 13)
        self.assertEqual(after.count("DESIGN_CANDIDATE"), 16)


class PromotedTierOneExactTokenTests(unittest.TestCase):
    ACCEPTED = {
        "FEDERAL": ("YES", "NO"),
        "LOCATION_TYPE": ("OPERATOR-CONTROLLED PROPERTY", "PIPELINE RIGHT-OF-WAY"),
        "CROSSING": ("YES", "NO"),
        "PIPE_FACILITY_TYPE": ("INTERSTATE", "INTRASTATE"),
        "CLASS_LOCATION_TYPE": ("CLASS 1 LOCATION", "CLASS 2 LOCATION", "CLASS 3 LOCATION", "CLASS 4 LOCATION"),
        "PRESSURE_RESTRICTION_IND": ("YES", "NO"),
    }

    def test_every_approved_train_observed_raw_token_is_accepted_exactly(self):
        for field, tokens in self.ACCEPTED.items():
            validator = VALIDATOR_REGISTRY[field].validator
            self.assertIsNotNone(validator)
            for raw_token in tokens:
                with self.subTest(field=field, token=raw_token):
                    self.assertTrue(validator(raw_token))

    def test_case_whitespace_punctuation_and_non_string_variants_are_rejected(self):
        for field, tokens in self.ACCEPTED.items():
            validator = VALIDATOR_REGISTRY[field].validator
            for raw_token in tokens:
                if " " in raw_token:
                    first_space = raw_token.index(" ")
                    internal_space_variant = raw_token[:first_space] + "  " + raw_token[first_space + 1:]
                else:
                    internal_space_variant = raw_token[:1] + " " + raw_token[1:]
                punctuation_variant = (raw_token.replace("-", "—", 1) if "-" in raw_token else raw_token + "!")
                variants = (raw_token.lower(), " " + raw_token, raw_token + " ", internal_space_variant, punctuation_variant, None, 123, raw_token.encode("ascii"))
                for variant in variants:
                    with self.subTest(field=field, token=raw_token, variant=repr(variant)):
                        self.assertFalse(validator(variant))

    def test_class_location_requires_the_complete_location_suffix(self):
        validator = VALIDATOR_REGISTRY["CLASS_LOCATION_TYPE"].validator
        for value in ("CLASS 1", "CLASS 1 LOCATIO", "CLASS 1 LOCATION ", "CLASS 1 location"):
            with self.subTest(value=value):
                self.assertFalse(validator(value))

    def test_only_the_six_owner_approved_tier_one_fields_are_ready(self):
        expected = set(self.ACCEPTED) | {"MOP_PSIG", "PIR_RADIUS", "OFF_WATER_DEPTH", "WATER_DEPTH", "ONSHORE_STATE_ABBREVIATION", "OFFSHORE_STATE_ABBREVIATION", "OFFSHORE_COUNTY_NAME"}
        actual = {field for field, spec in VALIDATOR_REGISTRY.items() if spec.readiness == "READY_FOR_IMPLEMENTATION"}
        self.assertEqual(actual, expected)
        for field in self.ACCEPTED:
            spec = VALIDATOR_REGISTRY[field]
            self.assertEqual(spec.rule_type, "EXACT_RAW_TOKEN")
            self.assertIn("NON_EXHAUSTIVE", spec.evidence_status)
            self.assertIn("HISTORICAL_CONTINUITY_UNVERIFIED", spec.evidence_status)
            self.assertIn("2010–2017", spec.dependency)
            self.assertIn("PHMSA revisions", spec.dependency)
            self.assertTrue(all(token.evidence_class == "TRAIN_OBSERVED_EXPORT_TOKEN" and token.accepted_by_candidate_validator for token in spec.token_metadata))


class ExactRawTokenTests(unittest.TestCase):
    def test_exact_tokens_are_case_punctuation_and_space_sensitive(self):
        validate = VALIDATOR_REGISTRY["LOCATION_TYPE"].validator
        self.assertTrue(validate("OPERATOR-CONTROLLED PROPERTY"))
        self.assertFalse(validate("operator-controlled property"))
        self.assertFalse(validate(" OPERATOR-CONTROLLED PROPERTY"))
        self.assertFalse(validate("OPERATOR-CONTROLLED PROPERTY "))
        self.assertFalse(validate("OPERATOR CONTROLLED PROPERTY"))

    def test_literal_outer_quotes_are_required_for_comma_tokens(self):
        cases = (
            ("WATER_SUBTYPE",
             '"BELOW WATER, PIPE ON OR ABOVE BOTTOM"',
             "BELOW WATER, PIPE ON OR ABOVE BOTTOM"),
            ("OFF_AREA_ACCIDENT_TYPE",
             '"BELOW WATER, PIPE ON OR ABOVE SEABED"',
             "BELOW WATER, PIPE ON OR ABOVE SEABED"),
            ("SYSTEM_PART_INVOLVED",
             '"ONSHORE PIPELINE, INCLUDING VALVE SITES"',
             "ONSHORE PIPELINE, INCLUDING VALVE SITES"),
        )
        for field, raw, quote_stripped in cases:
            with self.subTest(field=field):
                validator = VALIDATOR_REGISTRY[field].validator
                self.assertTrue(validator(raw))
                self.assertFalse(validator(quote_stripped))

    def test_slash_is_preserved_as_part_of_exact_token(self):
        validator = VALIDATOR_REGISTRY["WATER_SUBTYPE"].validator
        self.assertTrue(validator("SHORELINE/BANK/MARSH CROSSING"))
        self.assertFalse(validator("SHORELINE;BANK;MARSH CROSSING"))

    def test_form_only_commodity_choices_are_not_accepted(self):
        validator = VALIDATOR_REGISTRY["COMMODITY_RELEASED_TYPE"].validator
        self.assertTrue(validator("NATURAL GAS"))
        self.assertFalse(validator("PROPANE GAS"))
        self.assertFalse(validator("SYNTHETIC GAS"))

    def test_no_unicode_normalization_or_punctuation_repair_occurs(self):
        validator = VALIDATOR_REGISTRY["CLASS_LOCATION_TYPE"].validator
        self.assertTrue(validator("CLASS 1 LOCATION"))
        self.assertFalse(validator("CLASS 1 LOCATIO\u0301N"))
        self.assertFalse(validator("CLASS 1-LOCATION"))

    def test_form_only_tokens_are_not_accepted(self):
        for field in ("BRIDGE_TYPE", "WATER_TYPE"):
            with self.subTest(field=field):
                spec = VALIDATOR_REGISTRY[field]
                self.assertFalse(spec.validator("CASED"))
                form_only = [
                    token for token in spec.token_metadata
                    if token.evidence_class == "FORM_CHOICE_ONLY_NOT_CONFIRMED_EXPORT"
                ]
                self.assertTrue(form_only)
                self.assertTrue(all(not t.accepted_by_candidate_validator for t in form_only))

    def test_form_only_metadata_symmetry_for_remaining_tier_one_fields(self):
        expected = {
            "PIPELINE_FUNCTION": {"TYPE C GATHERING"},
            "OCS_TYPE": {
                "OCS–Alaska", "OCS–Atlantic", "OCS–Gulf of Mexico",
                "OCS–Pacific", "OCS–Gulf of America",
            },
            "OFF_AREA_ACCIDENT_TYPE": {
                "shoreline/shore approach", "below-water burial/position",
                "splash zone", "riser outside splash zone",
            },
        }
        for field, expected_values in expected.items():
            with self.subTest(field=field):
                spec = VALIDATOR_REGISTRY[field]
                form_only = {
                    token.raw_value for token in spec.token_metadata
                    if token.evidence_class == "FORM_CHOICE_ONLY_NOT_CONFIRMED_EXPORT"
                }
                self.assertEqual(form_only, expected_values)
                self.assertTrue(all(
                    not token.accepted_by_candidate_validator
                    for token in spec.token_metadata
                    if token.evidence_class == "FORM_CHOICE_ONLY_NOT_CONFIRMED_EXPORT"
                ))
                for value in expected_values:
                    self.assertFalse(spec.validator(value))

    def test_observed_tokens_have_provenance_and_are_not_declared_exhaustive(self):
        for spec in VALIDATOR_REGISTRY.values():
            for token in spec.token_metadata:
                self.assertTrue(token.raw_value)
                self.assertTrue(token.source)
                self.assertIn(token.evidence_class, {
                    "TRAIN_OBSERVED_EXPORT_TOKEN",
                    "FORM_CHOICE_ONLY_NOT_CONFIRMED_EXPORT",
                })
                if token.evidence_class == "TRAIN_OBSERVED_EXPORT_TOKEN":
                    self.assertEqual(token.observed_coverage,
                                     "2010–2017; aggregate observations; not exhaustive")
                    self.assertIsNone(token.source_revision)


class NumericLexicalTests(unittest.TestCase):
    NUMERIC_FIELDS = ("MOP_PSIG", "PIR_RADIUS", "OFF_WATER_DEPTH", "WATER_DEPTH")

    def test_numeric_grammar_accepts_ascii_integer_and_decimal_forms(self):
        for field in self.NUMERIC_FIELDS:
            validator = VALIDATOR_REGISTRY[field].validator
            for value in ("0", "0007", "12.5", "000.025"):
                with self.subTest(field=field, value=value):
                    self.assertTrue(validator(value))

    def test_numeric_grammar_rejects_noncanonical_or_non_ascii_forms(self):
        rejected = (
            "+1", "-1", ".5", "5.", "1e3", "1E3", "1,000", "1 000",
            " 12", "12 ", "1 2", "١٢", "１２", "12\n", "12\r", "12\t",
        )
        for field in self.NUMERIC_FIELDS:
            validator = VALIDATOR_REGISTRY[field].validator
            for value in rejected:
                with self.subTest(field=field, value=value):
                    self.assertFalse(validator(value))

    def test_fullmatch_numeric_validators_reject_trailing_newline_and_whitespace(self):
        for field in self.NUMERIC_FIELDS:
            validator = VALIDATOR_REGISTRY[field].validator
            for value in ("12\n", "12\r", "12\t", "\n12", " 12", "12 "):
                with self.subTest(field=field, value=repr(value)):
                    self.assertFalse(validator(value))

    def test_water_depth_unknown_is_exact_and_field_specific(self):
        self.assertTrue(VALIDATOR_REGISTRY["WATER_DEPTH"].validator("UNKNOWN"))
        for value in ("unknown", "Unknown", " UNKNOWN", "UNKNOWN "):
            self.assertFalse(VALIDATOR_REGISTRY["WATER_DEPTH"].validator(value))
        for field in ("MOP_PSIG", "PIR_RADIUS", "OFF_WATER_DEPTH"):
            self.assertFalse(VALIDATOR_REGISTRY[field].validator("UNKNOWN"))

    def test_no_numeric_bounds_or_precision_caps_are_applied(self):
        for field in self.NUMERIC_FIELDS:
            validator = VALIDATOR_REGISTRY[field].validator
            self.assertTrue(validator("999999999999999999999999999999"))
            self.assertTrue(validator("1.12345678901234567890123456789"))


class PostalCodeTests(unittest.TestCase):
    def test_exact_owner_approved_56_code_reference(self):
        self.assertEqual(len(USPS_PUBLICATION_28_CODES), 56)
        for field in ("ONSHORE_STATE_ABBREVIATION", "OFFSHORE_STATE_ABBREVIATION"):
            validator = VALIDATOR_REGISTRY[field].validator
            for code in USPS_PUBLICATION_28_CODES:
                with self.subTest(field=field, code=code):
                    self.assertTrue(validator(code))

    def test_postal_reference_source_snapshot_and_scope_are_recorded(self):
        self.assertEqual(USPS_REFERENCE_URL,
                         "https://pe.usps.com/text/pub28/pub28apb.htm")
        self.assertEqual(USPS_REFERENCE_SNAPSHOT_DATE, "2026-11-29")

    def test_postal_reference_rejects_lowercase_arbitrary_and_excluded_codes(self):
        rejected = ("ca", "ZZ", "FM", "MH", "PW", "AA", "AE", "AP", " CA", "CA ")
        for field in ("ONSHORE_STATE_ABBREVIATION", "OFFSHORE_STATE_ABBREVIATION"):
            validator = VALIDATOR_REGISTRY[field].validator
            for code in rejected:
                with self.subTest(field=field, code=code):
                    self.assertFalse(validator(code))


class OffshoreCountyPrintableTests(unittest.TestCase):
    def test_cp1252_decoded_printable_examples_are_accepted_without_normalization(self):
        raw_values = (
            "Québec County",
            "O’Brien Parish",
            "  County Name  ",
            "St. John’s Parish",
            "Euro € County",
        )
        for raw in raw_values:
            decoded = raw.encode("cp1252").decode("cp1252")
            with self.subTest(value=raw):
                self.assertTrue(offshore_county_name_printable(decoded))
                self.assertEqual(decoded, raw)

    def test_cp1252_control_characters_are_rejected(self):
        rejected = (
            "County\tName", "County\rName", "County\nName",
            "County\x00Name", "County\x01Name", "County\x1fName",
            "County\x7fName", "County\x81Name", "County\x8dName",
            "County\x9fName",
        )
        for value in rejected:
            with self.subTest(value=repr(value)):
                self.assertFalse(offshore_county_name_printable(value))

    def test_county_predicate_rejects_non_strings_and_blank_values(self):
        for value in (None, 17, b"County", "", " ", "   \t  ", "\r\n"):
            with self.subTest(value=repr(value)):
                self.assertFalse(offshore_county_name_printable(value))

    def test_county_predicate_accepts_spaces_at_boundaries_but_does_not_trim(self):
        value = "  North Parish  "
        self.assertTrue(offshore_county_name_printable(value))
        self.assertEqual(value, "  North Parish  ")


class MissingnessCompatibilityTests(unittest.TestCase):
    def test_existing_missingness_blank_precedence_is_unchanged(self):
        for value in (None, "", " ", "   \t  ", "\r\n"):
            with self.subTest(value=repr(value)):
                self.assertEqual(
                    classify_missingness(value, validator=lambda _: True),
                    "ELIGIBLE_BUT_BLANK",
                )

    def test_checkbox_blank_is_not_no(self):
        for field in (
            "BRIDGE_CROSSING_IND", "RAILROAD_CROSSING_IND",
            "ROAD_CROSSING_IND", "WATER_CROSSING_IND",
        ):
            spec = VALIDATOR_REGISTRY[field]
            self.assertTrue(spec.validator("YES"))
            self.assertFalse(spec.validator("NO"))
            self.assertEqual(classify_missingness("", validator=spec.validator),
                             "ELIGIBLE_BUT_BLANK")

    def test_water_depth_unknown_is_nonblank_distinct_from_zero_and_blank(self):
        validator = VALIDATOR_REGISTRY["WATER_DEPTH"].validator
        self.assertEqual(classify_missingness("UNKNOWN", validator=validator),
                         "OBSERVED_VALID")
        self.assertEqual(classify_missingness("0", validator=validator),
                         "OBSERVED_VALID")
        self.assertEqual(classify_missingness("", validator=validator),
                         "ELIGIBLE_BUT_BLANK")

    def test_no_new_structural_not_applicable_rule_is_introduced(self):
        for spec in VALIDATOR_REGISTRY.values():
            expected = (
                "BLOCKED" if spec.validator is None else
                "READY_FOR_IMPLEMENTATION" if spec.field in {
                    "MOP_PSIG", "PIR_RADIUS", "OFF_WATER_DEPTH", "WATER_DEPTH",
                    "ONSHORE_STATE_ABBREVIATION", "OFFSHORE_STATE_ABBREVIATION",
                    "OFFSHORE_COUNTY_NAME", "FEDERAL", "LOCATION_TYPE", "CROSSING",
                    "PIPE_FACILITY_TYPE", "CLASS_LOCATION_TYPE", "PRESSURE_RESTRICTION_IND",
                } else "DESIGN_CANDIDATE"
            )
            self.assertEqual(spec.readiness, expected)
        with self.assertRaises(Exception):
            classify_missingness("synthetic", structural_not_applicable=True,
                                 validator=lambda _: True)


class ReadinessAndInterfaceBoundaryTests(unittest.TestCase):
    def test_value_only_callable_does_not_claim_year_specific_validation(self):
        for spec in VALIDATOR_REGISTRY.values():
            for token in spec.token_metadata:
                if token.evidence_class == "TRAIN_OBSERVED_EXPORT_TOKEN":
                    self.assertIsNone(token.source_revision)
                    self.assertEqual(token.observed_coverage,
                                     "2010–2017; aggregate observations; not exhaustive")

    def test_only_thirteen_approved_bounded_rules_are_ready_and_export_stays_blocked(self):
        ready = {
            name for name, spec in VALIDATOR_REGISTRY.items()
            if spec.readiness == "READY_FOR_IMPLEMENTATION"
        }
        self.assertEqual(ready, {
            "MOP_PSIG", "PIR_RADIUS", "OFF_WATER_DEPTH", "WATER_DEPTH",
            "ONSHORE_STATE_ABBREVIATION", "OFFSHORE_STATE_ABBREVIATION",
            "OFFSHORE_COUNTY_NAME", "FEDERAL", "LOCATION_TYPE", "CROSSING",
            "PIPE_FACILITY_TYPE", "CLASS_LOCATION_TYPE", "PRESSURE_RESTRICTION_IND",
        })
        self.assertEqual(
            sum(s.readiness == "READY_FOR_IMPLEMENTATION"
                for s in VALIDATOR_REGISTRY.values()),
            13,
        )
        with self.assertRaises(ValidatorReadinessError):
            export_production_validators()


if __name__ == "__main__":
    unittest.main()
