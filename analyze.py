# analyze.py
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# Optional SciPy for nicer stats; code falls back if unavailable
try:
    from scipy import stats
    HAVE_SCIPY = True
except Exception:
    HAVE_SCIPY = False

def pearson_corr(x, y):
    # Simple fallback if SciPy is missing
    x = np.asarray(x, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    x = x - x.mean()
    y = y - y.mean()
    num = (x * y).sum()
    den = np.sqrt((x * x).sum() * (y * y).sum())
    return float(num / den)

def main():
    df = pd.read_csv("results_raw.csv")

    # Aggregate stats
    grp = df.groupby(["impl","prefix_len"])["elapsed_ns"]
    summary = grp.agg(['count','mean','std']).reset_index()
    summary["sem"] = summary["std"] / np.sqrt(summary["count"])
    summary.to_csv("summary_stats.csv", index=False)
    print("Saved summary_stats.csv")

    # Line plot with error bars
    L = int(df["prefix_len"].max())
    plt.figure()
    for impl in ["naive", "consttime"]:
        s = summary[summary["impl"] == impl]
        plt.errorbar(s["prefix_len"], s["mean"], yerr=s["sem"], marker="o", capsize=3, label=impl)
    plt.xlabel("Matching prefix length (bytes)")
    plt.ylabel("Mean elapsed time (ns)")
    plt.title("Timing vs. matching prefix length")
    plt.legend()
    plt.tight_layout()
    plt.savefig("means_errorbars.png", dpi=180)
    plt.close()
    print("Saved means_errorbars.png")

    # Boxplots at three representative points: 0, mid, full
    sel = [0, L // 2, L]
    sub = df[df["prefix_len"].isin(sel)]
    data, labels = [], []
    for impl in ["naive", "consttime"]:
        for k in sel:
            data.append(sub[(sub["impl"]==impl) & (sub["prefix_len"]==k)]["elapsed_ns"].values)
            labels.append(f"{impl}\n{k}")
    plt.figure()
    plt.boxplot(data, labels=labels, showfliers=False)
    plt.ylabel("Elapsed time (ns)")
    plt.title("Distributions at selected prefix lengths")
    plt.tight_layout()
    plt.savefig("boxplots.png", dpi=180)
    plt.close()
    print("Saved boxplots.png")

    # Correlation summary
    lines = []
    for impl in ["naive","consttime"]:
        s = df[df["impl"]==impl]
        x = s["prefix_len"].values
        y = s["elapsed_ns"].values
        if HAVE_SCIPY:
            rho, p = stats.spearmanr(x, y)
            lines.append(f"{impl}: Spearman rho={rho:.3f}, p={p:.3e}")
        else:
            r = pearson_corr(x, y)
            lines.append(f"{impl}: Pearson r={r:.3f} (SciPy not installed; Spearman skipped)")
    if HAVE_SCIPY:
        # Welch t-test: naive full match vs naive zero match
        Lmax = L
        a = df[(df["impl"]=="naive")&(df["prefix_len"]==0)]["elapsed_ns"].values
        b = df[(df["impl"]=="naive")&(df["prefix_len"]==Lmax)]["elapsed_ns"].values
        t, p = stats.ttest_ind(b, a, equal_var=False)
        lines.append(f"naive: t-test (full vs zero): t={t:.2f}, p={p:.3e}")

    with open("stats_summary.txt","w") as f:
        f.write("\n".join(lines))
    print("Saved stats_summary.txt")
    print("\n".join(lines))

if __name__ == "__main__":
    main()
