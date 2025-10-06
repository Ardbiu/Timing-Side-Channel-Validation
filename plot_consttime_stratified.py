# plot_consttime_stratified.py
import pandas as pd, matplotlib.pyplot as plt

df = pd.read_csv("results_raw.csv")
if "secret_len" not in df.columns:
    L = int(df["prefix_len"].max())
    df["secret_len"] = L

const_df = df[df.impl=="consttime"]

plt.figure(figsize=(8,5))
for L, sub in const_df.groupby("secret_len"):
    g = sub.groupby("prefix_len")["elapsed_ns"].mean()
    plt.plot(g.index, g.values, marker="o", label=f"L={L}")

plt.xlabel("Matching prefix length (bytes)")
plt.ylabel("Mean elapsed time (ns)")
plt.title("Const-time means by prefix, stratified by secret length")
plt.legend()
plt.tight_layout()
plt.savefig("consttime_stratified_means.png")
print("Saved consttime_stratified_means.png")
