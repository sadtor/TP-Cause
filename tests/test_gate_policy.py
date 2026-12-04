import unittest

from tp_cause.gate_policy import (
    GATE_PARENT_FIELDS, MDM_V1_1_STATES, classify_blank_target_state,
    collect_parent_anomalies,
)


class GatePolicyTests(unittest.TestCase):
    def parents(self, **overrides):
        values = {
            "ON_OFF_SHORE": "ONSHORE", "OFF_ACCIDENT_ORIGIN": "",
            "CROSSING": "YES", "WATER_CROSSING_IND": "YES",
            "NOT_FLAMMABLE_IND": "",
        }
        values.update(overrides)
        return values

    def test_five_states_and_five_gate_parents(self):
        self.assertEqual(len(MDM_V1_1_STATES), 5)
        self.assertEqual(len(GATE_PARENT_FIELDS), 5)

    def test_nine_conditional_ready_field_rules(self):
        p = self.parents()
        self.assertEqual(classify_blank_target_state("PIR_RADIUS", self.parents(NOT_FLAMMABLE_IND="NOT FLAMMABLE")), "STRUCTURAL_NOT_APPLICABLE")
        self.assertEqual(classify_blank_target_state("PIR_RADIUS", p), "GATE_UNKNOWN_PARENT")
        self.assertEqual(classify_blank_target_state("OFF_WATER_DEPTH", p), "STRUCTURAL_NOT_APPLICABLE")
        self.assertEqual(classify_blank_target_state("OFF_WATER_DEPTH", self.parents(ON_OFF_SHORE="OFFSHORE")), "ELIGIBLE_BUT_BLANK")
        self.assertEqual(classify_blank_target_state("WATER_DEPTH", self.parents(WATER_CROSSING_IND="")), "GATE_UNKNOWN_PARENT")
        self.assertEqual(classify_blank_target_state("WATER_DEPTH", self.parents(CROSSING="NO")), "STRUCTURAL_NOT_APPLICABLE")
        self.assertEqual(classify_blank_target_state("WATER_DEPTH", self.parents(ON_OFF_SHORE="OFFSHORE")), "STRUCTURAL_NOT_APPLICABLE")
        self.assertEqual(classify_blank_target_state("WATER_DEPTH", p), "ELIGIBLE_BUT_BLANK")
        self.assertEqual(classify_blank_target_state("ONSHORE_STATE_ABBREVIATION", self.parents(ON_OFF_SHORE="OFFSHORE")), "STRUCTURAL_NOT_APPLICABLE")
        self.assertEqual(classify_blank_target_state("OFFSHORE_STATE_ABBREVIATION", self.parents(ON_OFF_SHORE="OFFSHORE", OFF_ACCIDENT_ORIGIN="ON THE OUTER CONTINENTAL SHELF (OCS)")), "STRUCTURAL_NOT_APPLICABLE")
        self.assertEqual(classify_blank_target_state("OFFSHORE_COUNTY_NAME", self.parents(ON_OFF_SHORE="OFFSHORE", OFF_ACCIDENT_ORIGIN="IN STATE WATERS")), "ELIGIBLE_BUT_BLANK")
        self.assertEqual(classify_blank_target_state("FEDERAL", self.parents(ON_OFF_SHORE="OFFSHORE")), "STRUCTURAL_NOT_APPLICABLE")
        self.assertEqual(classify_blank_target_state("LOCATION_TYPE", p), "ELIGIBLE_BUT_BLANK")
        self.assertEqual(classify_blank_target_state("CROSSING", self.parents(ON_OFF_SHORE="OFFSHORE")), "STRUCTURAL_NOT_APPLICABLE")

    def test_exact_matching_fails_closed(self):
        self.assertEqual(classify_blank_target_state("WATER_DEPTH", self.parents(ON_OFF_SHORE=" onshore ")), "GATE_UNKNOWN_PARENT")
        self.assertEqual(classify_blank_target_state("OFFSHORE_COUNTY_NAME", self.parents(ON_OFF_SHORE="OFFSHORE", OFF_ACCIDENT_ORIGIN="OCS")), "GATE_UNKNOWN_PARENT")
        self.assertEqual(classify_blank_target_state("WATER_DEPTH", self.parents(WATER_CROSSING_IND="NO")), "GATE_UNKNOWN_PARENT")

    def test_anomaly_ledgers_are_separate_and_blank_checkbox_is_not_noncanonical(self):
        consistency, noncanonical = collect_parent_anomalies(
            "R1", "Train", self.parents(CROSSING="NO", WATER_CROSSING_IND="YES"))
        self.assertEqual([x[2] for x in consistency],
                         ["ONSHORE_CROSSING_NO_WITH_WATER_CROSSING_YES"])
        self.assertEqual(noncanonical, [])
        consistency, noncanonical = collect_parent_anomalies(
            "R2", "Train", self.parents(ON_OFF_SHORE="OFFSHORE", CROSSING="YES",
                                         WATER_CROSSING_IND="NO", OFF_ACCIDENT_ORIGIN="OCS"))
        self.assertIn("OFFSHORE_WITH_NONBLANK_CROSSING", [x[2] for x in consistency])
        self.assertEqual({x[2] for x in noncanonical},
                         {"OFF_ACCIDENT_ORIGIN", "WATER_CROSSING_IND"})
        _, blank_checkbox = collect_parent_anomalies(
            "R3", "Train", self.parents(WATER_CROSSING_IND=""))
        self.assertEqual(blank_checkbox, [])


if __name__ == "__main__":
    unittest.main()
