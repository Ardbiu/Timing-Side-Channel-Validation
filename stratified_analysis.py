# stratified_analysis.py
import pandas as pd, numpy as np

df = pd.read_csv("results_raw.csv")

# If results_raw.csv doesn't have secret_len (old runs), backfill a single length
if "secret_len" not in df.columns:
    L = int(df["prefix_len"].max())
    df["secret_len"] = L

rows = []
for impl in sorted(df["impl"].unique()):
    for L in sorted(df["secret_len"].unique()):
        sub = df[(df.impl == impl) & (df.secret_len == L)]
        if len(sub) >= 3:
            rho = sub["elapsed_ns"].corr(sub["prefix_len"], method="spearman")
            # simple slope via least squares (for intuition)
            x = sub["prefix_len"].values.astype(float)
            y = sub["elapsed_ns"].values.astype(float)
            A = np.vstack([x, np.ones_like(x)]).T
            slope, intercept = np.linalg.lstsq(A, y, rcond=None)[0]
            rows.append((impl, int(L), float(rho), float(slope), len(sub)))

out = pd.DataFrame(rows, columns=["impl","secret_len","spearman_rho","slope_ns_per_byte","n"])
out.to_csv("correlation_by_len.csv", index=False)

# quick human-readable summary
summary = out.groupby("impl")["spearman_rho"].agg(["median","mean","min","max","count"])
summary.to_csv("stratified_summary.csv")
print("Wrote correlation_by_len.csv and stratified_summary.csv")
print("\n== Per-impl Spearman rho across secret lengths ==")
print(summary)
