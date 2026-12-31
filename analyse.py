"""Agreement between human ratings and the LLM judge. Author: Marek Porycki."""
import argparse, csv, itertools, json
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent

def wkappa(x, y, k=3):
    """Cohen's kappa with quadratic weights; None when undefined."""
    x, y = np.asarray(x, int), np.asarray(y, int)
    if len(x) == 0: return None
    o = np.zeros((k, k)); np.add.at(o, (x, y), 1); o /= o.sum()
    w = (np.arange(k)[:, None] - np.arange(k)[None]) ** 2 / (k - 1) ** 2
    e = (w * np.outer(o.sum(1), o.sum(0))).sum()
    return None if e == 0 else float(1 - (w * o).sum() / e)

def boot(x, y, n=5000, seed=1):
    r = np.random.default_rng(seed); x, y = np.array(x), np.array(y); v = []
    for _ in range(n):
        i = r.integers(0, len(x), len(x)); k = wkappa(x[i], y[i])
        if k is not None: v.append(k)
    return [float(q) for q in np.percentile(v, [2.5, 97.5])] if v else None

def compare(a, b, ci=True):
    ids = sorted(set(a) & set(b)); ok = [i for i in ids if a[i] in "012" and b[i] in "012"]
    x, y = [int(a[i]) for i in ok], [int(b[i]) for i in ok]
    if not ok: return {"n": 0, "abstained": len(ids)}
    m = [[sum(p == r and q == c for p, q in zip(x, y)) for c in range(3)] for r in range(3)]
    return {"n": len(ok), "abstained": len(ids) - len(ok), "exact": float(np.mean(np.array(x) == np.array(y))), "kappa_w": wkappa(x, y),
            "ci95": boot(x, y) if ci else None, "mean_difference_second_minus_first": float(np.mean(np.array(y) - np.array(x))), "matrix_rows_first": m}

def precision(n=60, reps=1500, seed=2):
    """Expected 95% interval width for n items, for three levels of agreement (simulation)."""
    r = np.random.default_rng(seed); p = np.array([.25, .40, .35]); out = []
    for keep in (.55, .70, .85):
        v = []
        for _ in range(reps):
            x = r.choice(3, n, p=p); y = np.where(r.random(n) < keep, x, r.choice(3, n, p=p)); k = wkappa(x, y)
            if k is not None: v.append(k)
        lo, hi = np.percentile(v, [2.5, 97.5]); out.append({"mean_kappa_w": round(float(np.mean(v)), 2), "range95": [round(float(lo), 2), round(float(hi), 2)]})
    return out

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--precision", action="store_true"); a = ap.parse_args()
    if a.precision: print(json.dumps(precision(), indent=1)); return
    H = defaultdict(lambda: {"1": {}, "2": {}})
    for p in sorted((ROOT / "ratings").glob("*.csv")):
        with open(p, encoding="utf-8-sig") as f:
            for r in csv.DictReader(f): H[r["rater"]][r["pass"]][r["item"]] = r["score"]
    if not H: raise SystemExit("No ratings/*.csv")
    with open(ROOT / "items_public.csv", encoding="utf-8") as f: meta = {r["id"]: r for r in csv.DictReader(f)}
    J = defaultdict(dict); errors = 0
    if (ROOT / "judge_scores.csv").exists():
        with open(ROOT / "judge_scores.csv", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["score"] == "ERR": errors += 1
                else: J[(r["model"], r["variant"], r["run"])][r["item"]] = r["score"]
    res = {"score_counts": {k: dict(Counter(v["1"].values())) for k, v in H.items()}, "test_retest": {k: compare(v["1"], v["2"]) for k, v in H.items() if v["2"]},
           "human_human": {f"{x} | {y}": compare(H[x]["1"], H[y]["1"]) for x, y in itertools.combinations(H, 2)}, "judge_errors": errors, "judge": {}}
    for model in sorted({k[0] for k in J}):
        A = {k[2]: v for k, v in J.items() if k[0] == model and k[1] == "A"}; B = {k[2]: v for k, v in J.items() if k[0] == model and k[1] == "B"}
        med = {}
        for i in meta:
            s = [int(v[i]) for v in A.values() if v.get(i, "N") in "012"]
            if any(i in v for v in A.values()): med[i] = str(int(np.median(s) + .5)) if s else "N"
        full = [i for i in meta if A and all(i in v for v in A.values())]
        res["judge"][model] = {"human_vs_judge_median": {k: compare(v["1"], med) for k, v in H.items()},
          "by_indicator_descriptive": {k: {q: compare({i: s for i, s in v["1"].items() if meta[i]["indicator"] == q}, med, False) for q in "TEDSA"} for k, v in H.items()},
          "identical_across_runs": float(np.mean([len({v[i] for v in A.values()}) == 1 for i in full])) if full and len(A) > 1 else None,
          "prompt_order_A1_vs_B1": compare(A["1"], B["1"]) if "1" in A and "1" in B else None}
    (ROOT / "results.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8"); print(json.dumps(res, ensure_ascii=False, indent=1))
if __name__ == "__main__": main()
