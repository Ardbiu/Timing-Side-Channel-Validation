import pandas as pd, numpy as np
df = pd.read_csv("results_raw.csv")
out = []

# Cohen's d: naive (full match vs zero match)
L = int(df["prefix_len"].max())
a = df[(df.impl=="naive")&(df.prefix_len==0)].elapsed_ns.values
b = df[(df.impl=="naive")&(df.prefix_len==L)].elapsed_ns.values
def cohend(x,y):
    nx, ny = len(x), len(y)
    s = np.sqrt(((nx-1)*np.var(x,ddof=1) + (ny-1)*np.var(y,ddof=1)) / (nx+ny-2))
    return (np.mean(y)-np.mean(x))/s
out.append(("cohen_d_naive_full_vs_zero", float(cohend(a,b))))

# 5/50/95th percentiles by impl & prefix
pct = df.groupby(["impl","prefix_len"]).elapsed_ns.quantile([0.05,0.5,0.95]).unstack().reset_index()
pct.to_csv("percentiles.csv", index=False)
pd.DataFrame(out, columns=["metric","value"]).to_csv("extra_stats.csv", index=False)
print("Wrote percentiles.csv and extra_stats.csv")
