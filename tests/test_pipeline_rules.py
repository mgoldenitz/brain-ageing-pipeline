"""
Unit tests for the shared analysis rules in scripts/pipeline_rules.py.

The tests use small inline tables only. They need no network, no raw scans and no files
from data/.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from pipeline_rules import SUB, apply_qc, bias_correct, h6_refined_rule, robust_z


def small_table():
    """Four scans.

    a: good on both ratings.
    b: whole-brain fail (rating 2), so excluded by the primary rule.
    c: IOP scan, whole-brain 1 (kept), subcortical fail (rating 2), first-pass whole-brain fail.
    d: Guy's scan, subcortical rating 1 (kept, subcortical volumes kept in primary).
    """
    d = pd.DataFrame({
        "site": ["Guys", "HH", "IOP", "Guys"],
        "qc_wb": [0, 2, 1, 0],
        "qc_sc": [0, 0, 2, 1],
        "qc_wb_first": [0, 2, 2, 0],
        "qc_sc_first": [0, 0, 2, 1],
    }, index=["a", "b", "c", "d"])
    for col in SUB:
        d[col] = 1.0
    return d


def test_primary_drops_whole_brain_fail_only():
    assert list(apply_qc(small_table(), "primary").index) == ["a", "c", "d"]


def test_primary_blanks_subcortical_fail_and_keeps_whole_brain():
    out = apply_qc(small_table(), "primary")
    assert out.loc["c", "qc_wb"] == 1
    assert out.loc["c", SUB].isna().all()
    assert (out.loc["d", SUB] == 1.0).all()


def test_first_pass_uses_first_pass_ratings():
    assert list(apply_qc(small_table(), "first_pass").index) == ["a", "d"]


def test_exclude_1s_drops_ratings_of_one():
    out = apply_qc(small_table(), "exclude_1s")
    assert list(out.index) == ["a", "d"]
    assert out.loc["d", SUB].isna().all()


def test_include_wb2_keeps_whole_brain_fail():
    assert "b" in apply_qc(small_table(), "include_wb2").index


def test_no_iop_drops_iop_scans():
    assert list(apply_qc(small_table(), "no_iop").index) == ["a", "d"]


def test_apply_qc_does_not_change_its_input():
    d = small_table()
    apply_qc(d, "primary")
    assert len(d) == 4
    assert (d.loc["c", SUB] == 1.0).all()


def test_robust_z_uses_median_and_scaled_mad():
    z = robust_z(pd.Series([1.0, 2.0, 3.0, 4.0, 100.0]))
    assert z.iloc[2] == 0.0
    assert np.isclose(z.iloc[4], 97 / (1.4826 * 1.0))


def test_robust_z_keeps_the_index_of_a_series():
    z = robust_z(pd.Series([10.0, 12.0, 14.0], index=["x", "y", "z"]))
    assert list(z.index) == ["x", "y", "z"]


def test_bias_correct_inverts_a_linear_fit():
    age = np.array([20.0, 40.0, 60.0, 80.0])
    train_pred = 0.5 * age + 10          # slope 0.5, intercept 10
    corrected = bias_correct(np.array([50.0, 30.0]), train_pred, age)
    assert np.allclose(corrected, [80.0, 40.0])


def test_bias_correct_returns_nan_when_slope_is_too_small():
    # Regression test for pre-registration deviation 5: a near-zero slope must not be divided by.
    age = np.array([20.0, 40.0, 60.0, 80.0])
    corrected = bias_correct(np.array([50.0, 30.0]), np.full(4, 50.0), age)
    assert np.isnan(corrected).all()
    assert corrected.shape == (2,)


def test_h6_refined_rule_supported_when_model_beats_baseline_and_unseen_site_is_worse():
    within = pd.Series([0.20, 0.30, 0.25])
    leave_out = pd.Series([0.10, 0.15, 0.10])
    assert h6_refined_rule(within, leave_out) is True


def test_h6_refined_rule_needs_ten_percent_skill_within_sites():
    within = pd.Series([0.05, 0.05, 0.05])
    leave_out = pd.Series([0.00, 0.00, 0.00])
    assert h6_refined_rule(within, leave_out) is False


def test_h6_refined_rule_fails_when_unseen_site_is_as_good():
    within = pd.Series([0.30, 0.30, 0.30])
    leave_out = pd.Series([0.30, 0.31, 0.30])
    assert h6_refined_rule(within, leave_out) is False
