# measure_secretlen.py
import csv, random, time, sys
import compare_impl as ci

TRIALS_PER_PREFIX = 3000
WARMUP = 800
SEED = 123

def warmup(secret):
    rng = random.Random(SEED)
    for _ in range(WARMUP):
        k = rng.randrange(0, len(secret) + 1)
        g = ci.make_guess_with_prefix(k, secret=secret)
        _ = ci.naive_compare(g, secret=secret)
        _ = ci.consttime_compare(g, secret=secret)

def run_for_secret(secret):
    random.seed(SEED)
    L = len(secret)
    rows = []
    tasks = []
    for k in range(L + 1):
        for _ in range(TRIALS_PER_PREFIX):
            tasks.append(("naive", k))
            tasks.append(("consttime", k))
    random.shuffle(tasks)

    warmup(secret)

    t0_all = time.perf_counter_ns()
    for impl, k in tasks:
        g = ci.make_guess_with_prefix(k, secret=secret)
        t0 = time.perf_counter_ns()
        if impl == "naive":
            ci.naive_compare(g, secret=secret)
        else:
            ci.consttime_compare(g, secret=secret)
        dt = time.perf_counter_ns() - t0
        rows.append((impl, k, dt, L))
    total_ns = time.perf_counter_ns() - t0_all
    out = f"results_secretL{L}.csv"
    with open(out, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["impl","prefix_len","elapsed_ns","secret_len"]); w.writerows(rows)
    print(f"Wrote {out}; runtime {total_ns/1e9:.2f}s.")

if __name__ == "__main__":
    # Usage: python measure_secretlen.py 8 10 16 32
    lengths = [int(x) for x in sys.argv[1:]] or [len(ci.SECRET)]
    for L in lengths:
        secret = (b"A"*L)  # arbitrary ASCII secret of length L
        run_for_secret(secret)
