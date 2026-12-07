"""
Shared rules for the analysis scripts. Each rule is written once here.

  apply_qc()          which scans and volumes an analysis uses (pre-registered exclusion rules 1 and 3)
  bias_correct()      brain-age bias correction with the slope safeguard (deviation 5)
  h6_refined_rule()   the refined H6 decision rule (deviation 6)
  robust_z()          robust z-score used for outlier flags
  SUB                 the 15 subcortical volumes

Used by: 10_harmonise.py, 12_brain_age.py, 18_exploratory_ml.py (apply_qc, SUB, bias_correct,
h6_refined_rule) and 03_qc_flags.py, 14_unblind.py, 14b_volume_flag_review.py,
17_brain_image_figures.py (robust_z). Tested in tests/test_pipeline_rules.py.
"""
import numpy as np
import pandas as pd

SUB = ["L_Thal", "L_Caud", "L_Puta", "L_Pall", "L_Hipp", "L_Amyg", "L_Accu",
       "R_Thal", "R_Caud", "R_Puta", "R_Pall", "R_Hipp", "R_Amyg", "R_Accu", "BrStem"]


def robust_z(x):
    """Robust z-score: (value - median) / (1.4826 x median absolute deviation)."""
    x = pd.Series(x, dtype=float)
    med = x.median()
    mad = (x - med).abs().median() * 1.4826
    return (x - med) / mad


def apply_qc(d, variant="primary"):
    """Return the scans and volumes used by one analysis variant.

    Rule 1: whole-brain rating 2 excludes the scan. Rule 3: subcortical rating 2 sets the
    15 subcortical volumes to missing. Variants change which ratings or sites are used.
    """
    d = d.copy()
    wb, sc = d["qc_wb"], d["qc_sc"]
    if variant == "first_pass":
        wb, sc = d["qc_wb_first"], d["qc_sc_first"]
    wb_limit = 1 if variant == "exclude_1s" else 2          # exclude ratings >= this
    sc_limit = 1 if variant == "exclude_1s" else 2
    if variant != "include_wb2":
        d = d[~(wb >= wb_limit)]
    d.loc[sc.loc[d.index] >= sc_limit, SUB] = np.nan
    if variant == "no_iop":
        d = d[d["site"] != "IOP"]
    return d


def bias_correct(pred, train_pred, train_age, min_slope=0.1):
    """Correct brain-age predictions for regression toward the mean.

    Fits train_pred against train_age (slope a, intercept b) and returns (pred - b) / a.
    If the slope is below min_slope, the model has learned almost nothing about age and the
    division is unstable, so every corrected value is NaN.
    """
    a, b = np.polyfit(train_age, train_pred, 1)
    if not a >= min_slope:
        return np.full_like(pred, np.nan)
    return (pred - b) / a


def h6_refined_rule(skill_within_site, skill_leave_site_out):
    """Refined H6 rule: supported if the model is at least 10% better than the mean-age
    baseline within sites (mean skill >= 0.10), and its advantage is smaller on an unseen
    site (mean leave-one-site-out skill below the within-site skill)."""
    return bool(skill_within_site.mean() >= 0.10
                and skill_leave_site_out.mean() < skill_within_site.mean())
