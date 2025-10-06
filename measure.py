# measure.py
import csv, random, time
from compare_impl import SECRET, naive_compare, consttime_compare, make_guess_with_prefix

# Tunables (increase TRIALS for stronger signal; decrease for speed)
TRIALS_PER_PREFIX = 2000   # 1000–5000 is typical; 2000 runs fast but is clear
WARMUP = 800               # discard warm-up runs to stabilize caches/VM
SEED = 42                  # fixed seed for reproducibility

def warmup():
    L = len(SECRET)
    rng = random.Random(SEED)
    for _ in range(WARMUP):
        k = rng.randrange(0, L + 1)
        g = make_guess_with_prefix(k)
        _ = naive_compare(g)
        _ = consttime_compare(g)

def main():
    random.seed(SEED)
    L = len(SECRET)
    rows = []

    # Build randomized task list: (impl, prefix_len) repeated TRIALS times each
    tasks = []
    for k in range(L + 1):
        for _ in range(TRIALS_PER_PREFIX):
            tasks.append(("naive", k))
            tasks.append(("consttime", k))
    random.shuffle(tasks)

    warmup()

    t0_all = time.perf_counter_ns()
    for impl, k in tasks:
        g = make_guess_with_prefix(k)
        t0 = time.perf_counter_ns()
        if impl == "naive":
            naive_compare(g)
        else:
            consttime_compare(g)
        dt = time.perf_counter_ns() - t0
        rows.append((impl, k, dt))

    total_ns = time.perf_counter_ns() - t0_all

    with open("results_raw.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["impl", "prefix_len", "elapsed_ns"])
        w.writerows(rows)

    print(f"Wrote results_raw.csv with {len(rows)} rows; runtime {total_ns/1e9:.2f}s.")

if __name__ == "__main__":
    main()
