"""Hypothesis testing: do low-performing (low-revenue) vendors earn higher margins?
H0: mean margin(Q1) == mean margin(Q2-Q4).  Welch t-test + 95% CI + Mann-Whitney."""
import json
import numpy as np
import pandas as pd
from scipy import stats
from . import config as C

def welch_ci(a, b, alpha=0.05):
    res = stats.ttest_ind(a, b, equal_var=False)          # Welch (unequal variances)
    se = np.sqrt(a.var(ddof=1)/len(a) + b.var(ddof=1)/len(b))
    diff = a.mean() - b.mean()
    tcrit = stats.t.ppf(1 - alpha/2, res.df)
    return res, (diff - tcrit*se, diff + tcrit*se), diff, se

def run_stats(sql_out):
    tiers = sql_out["05_margin_by_tier"]
    low  = tiers.loc[tiers.PerformanceTier == "Low (Q1)", "ProfitMargin"].dropna().values
    rest = tiers.loc[tiers.PerformanceTier != "Low (Q1)", "ProfitMargin"].dropna().values
    top  = tiers.loc[tiers.PerformanceTier == "Top (Q4)", "ProfitMargin"].dropna().values

    res, ci, diff, se = welch_ci(low, rest)
    res_top, ci_top, diff_top, _ = welch_ci(low, top)
    mw = stats.mannwhitneyu(low, rest, alternative="two-sided")
    sp = np.sqrt(((len(low)-1)*low.var(ddof=1) + (len(rest)-1)*rest.var(ddof=1))
                 / (len(low)+len(rest)-2))
    out = {
        "n_low": len(low), "n_rest": len(rest),
        "mean_margin_low": round(float(low.mean()), 4),
        "mean_margin_rest": round(float(rest.mean()), 4),
        "diff_pp": round(float(diff)*100, 2),
        "relative_lift_pct": round(float(low.mean()/rest.mean() - 1)*100, 1),
        "ci95_pp": [round(ci[0]*100, 2), round(ci[1]*100, 2)],
        "t_stat": round(float(res.statistic), 3), "df": round(float(res.df), 1),
        "p_value": float(res.pvalue),
        "cohens_d": round(float(diff/sp), 3),
        "mann_whitney_p": float(mw.pvalue),
        "q1_vs_q4_diff_pp": round(float(diff_top)*100, 2),
        "q1_vs_q4_p": float(res_top.pvalue),
    }
    # Bulk purchasing: rank correlation between order size and cost-to-list ratio
    pur = pd.read_csv(C.RAW / "purchases.csv")
    pp = pd.read_csv(C.RAW / "purchase_prices.csv")[["Brand", "PurchasePrice"]]
    j = pur.merge(pp, on="Brand", suffixes=("_paid", "_list"))
    sample = j.sample(min(20_000, len(j)), random_state=C.SEED)
    rho, p_rho = stats.spearmanr(sample["Quantity"], sample["PurchasePrice_paid"]/sample["PurchasePrice_list"])
    out["bulk_spearman_rho"] = round(float(rho), 3)
    out["bulk_spearman_p"] = float(p_rho)

    (C.REPORTS / "stats_results.json").write_text(json.dumps(out, indent=2))
    sig = "REJECT H0" if out["p_value"] < 0.05 else "fail to reject H0"
    print(f"[stats] Low-tier margin {out['mean_margin_low']:.1%} vs rest {out['mean_margin_rest']:.1%} "
          f"→ +{out['diff_pp']}pp, 95% CI {out['ci95_pp']}, p={out['p_value']:.2e} → {sig}")
    return out

if __name__ == "__main__":
    from .run_sql import run_sql
    run_stats(run_sql())
