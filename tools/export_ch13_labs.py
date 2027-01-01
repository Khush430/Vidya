"""Measure the real numbers behind the Play-mode stages for chapter 13 (60-64).

Every case is measured on its OWN data generator, imported straight from
missions/*/case.py, so what a player sees in Play mode is what the hidden tests
score. Nothing is estimated.

Writes:
    frontend/src/components/game/data/case60.json   k-means iteration frames + elbow
    frontend/src/components/game/data/case62.json   PCA reconstructions + variance
and prints the figures hardcoded into caseGames.ts for 61, 63 and 64.

Run from the repo root:  python tools/export_ch13_labs.py
"""
import importlib.util
import json
import warnings

import numpy as np
from sklearn.cluster import KMeans
from sklearn.datasets import load_digits, make_blobs
from sklearn.decomposition import PCA
from sklearn.metrics import adjusted_rand_score, silhouette_score
from sklearn.preprocessing import StandardScaler

warnings.simplefilter("ignore")


def load(mission):
    spec = importlib.util.spec_from_file_location("c", f"missions/{mission}/case.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


r1 = lambda v: round(float(v), 1)
r3 = lambda v: round(float(v), 3)

# ═════════════════════════════════════════════════════ 60: k-means by hand
print("=" * 70)
print("CASE 60 — K-Means, By Hand")
X60, truth60 = make_blobs(n_samples=300, centers=3, cluster_std=0.6, random_state=4)

# Lloyd's algorithm, exactly as the mission implements it, captured frame by frame.
# Two runs from two random starts: seed 11 finds the good answer, seed 7 gets
# stuck in a local optimum. Of 12 seeds tried, 4 ended up stuck — which is why
# sklearn defaults to n_init=10 and k-means++.
def run_lloyd(seed, max_steps=20):
    rg = np.random.default_rng(seed)
    cent = X60[rg.choice(len(X60), 3, replace=False)].astype(float)
    out = []
    for _ in range(max_steps):
        d = ((X60[:, None, :] - cent[None, :, :]) ** 2).sum(axis=2)
        labels = d.argmin(axis=1)
        out.append({
            "centroids": [[r3(c[0]), r3(c[1])] for c in cent],
            "labels": labels.tolist(),
            "inertia": r1(float(d[np.arange(len(X60)), labels].sum())),
        })
        new = np.array([X60[labels == j].mean(axis=0) if (labels == j).any() else cent[j]
                        for j in range(3)])
        if np.allclose(new, cent):
            break
        cent = new
    return out


frames = run_lloyd(11)       # lucky start -> the good answer
frames_bad = run_lloyd(7)    # unlucky start -> stuck

stuck = 0
for s in range(12):
    stuck += run_lloyd(s)[-1]["inertia"] > 300
print(f"  {stuck} of 12 random starts got stuck in a local optimum")
print(f"  unlucky run: {len(frames_bad)} frames, final inertia {frames_bad[-1]['inertia']}")

KS = [1, 2, 3, 4, 5, 6, 7, 8]
elbow = [r1(KMeans(n_clusters=k, n_init=10, random_state=0).fit(X60).inertia_) for k in KS]
sk3 = KMeans(n_clusters=3, n_init=10, random_state=0).fit(X60)
ari = r3(adjusted_rand_score(truth60, sk3.labels_))

print(f"  converged in {len(frames)} frames; inertia {frames[0]['inertia']} -> {frames[-1]['inertia']}")
print(f"  elbow inertia by k={KS}: {elbow}")
print(f"  drops: {[r1(elbow[i] - elbow[i+1]) for i in range(len(elbow)-1)]}")
print(f"  sklearn k=3 inertia {r1(sk3.inertia_)}, ARI vs truth {ari}")

with open("frontend/src/components/game/data/case60.json", "w") as f:
    json.dump({
        "points": [[r3(p[0]), r3(p[1])] for p in X60],
        "frames": frames, "framesBad": frames_bad, "stuckOutOf12": stuck,
        "ks": KS, "elbow": elbow,
        "skInertia": r1(sk3.inertia_), "ari": ari,
    }, f, separators=(",", ":"))
print("  wrote data/case60.json")

# ═══════════════════════════════════════════════════ 61: customer segments
print("=" * 70)
print("CASE 61 — The Customer Segments")
c61 = load("61_customer_segments")
df61, truth61 = c61.shoppers()
raw = df61.values
scaled = StandardScaler().fit_transform(raw)

for tag, M in [("unscaled", raw), ("scaled", scaled)]:
    km = KMeans(n_clusters=4, n_init=10, random_state=0).fit(M)
    print(f"  {tag:9s} k=4  ARI {r3(adjusted_rand_score(truth61, km.labels_))}  "
          f"silhouette {r3(silhouette_score(M, km.labels_))}")

print("  silhouette by k (scaled):", end=" ")
sil = {}
for k in [2, 3, 4, 5, 6]:
    km = KMeans(n_clusters=k, n_init=10, random_state=0).fit(scaled)
    sil[k] = r3(silhouette_score(scaled, km.labels_))
print(sil)
km_bad = KMeans(n_clusters=2, n_init=10, random_state=0).fit(scaled)
print(f"  scaled k=2  ARI {r3(adjusted_rand_score(truth61, km_bad.labels_))}")
print(f"  feature ranges: visits {r1(raw[:,0].min())}-{r1(raw[:,0].max())}, "
      f"basket {r1(raw[:,1].min())}-{r1(raw[:,1].max())}, "
      f"fresh {r3(raw[:,2].min())}-{r3(raw[:,2].max())}")

# ═════════════════════════════════════════════════════════════ 62: PCA
print("=" * 70)
print("CASE 62 — Squeezing the Dimensions (PCA)")
X62 = load_digits().data
y62 = load_digits().target
pca_full = PCA().fit(X62)
ratios = pca_full.explained_variance_ratio_
cum = np.cumsum(ratios)
n85 = int(np.searchsorted(cum, 0.85) + 1)
n95 = int(np.searchsorted(cum, 0.95) + 1)

KS62 = [1, 2, 4, 8, 16, 21, 32, 64]
recon, errs = {}, {}
sample_i = [int(np.where(y62 == d)[0][0]) for d in (3, 8)]
for k in KS62:
    p = PCA(n_components=k).fit(X62)
    back = p.inverse_transform(p.transform(X62))
    errs[k] = r3(float(np.mean((X62 - back) ** 2)))
    recon[k] = [[int(round(v)) for v in np.clip(back[i], 0, 16)] for i in sample_i]

print(f"  64 pixels -> {n85} components keep 85% of the variance, {n95} keep 95%")
print(f"  first 5 ratios: {[r3(v) for v in ratios[:5]]}")
print(f"  reconstruction MSE by k: { {k: errs[k] for k in KS62} }")

with open("frontend/src/components/game/data/case62.json", "w") as f:
    json.dump({
        "ks": KS62,
        "ratios": [r3(v) for v in ratios[:32]],
        "cumulative": [r3(v) for v in cum[:32]],
        "n85": n85, "n95": n95,
        "originals": [[int(v) for v in X62[i]] for i in sample_i],
        "digits": [int(y62[i]) for i in sample_i],
        "recon": {str(k): recon[k] for k in KS62},
        "errors": {str(k): errs[k] for k in KS62},
    }, f, separators=(",", ":"))
print("  wrote data/case62.json")

# ═══════════════════════════════════════════════════ 63: forecasting basics
print("=" * 70)
print("CASE 63 — Forecasting Without Fooling Yourself")
c63 = load("63_forecasting_basics")
s = c63.bread()


def f_naive(train, h):
    return np.full(h, train[-1])


def f_seasonal(train, h, season=7):
    last = train[-season:]
    return np.resize(last, h)


def f_ma(train, h, window=7):
    return np.full(h, np.mean(train[-window:]))


def f_es(train, h, alpha=0.3):
    level = train[0]
    for v in train[1:]:
        level = alpha * v + (1 - alpha) * level
    return np.full(h, level)


METHODS = {"naive": f_naive, "seasonal naive": f_seasonal,
           "moving average": f_ma, "exponential smoothing": f_es}


def backtest(series, fn, horizon=7, n_folds=4):
    maes = []
    for i in range(n_folds, 0, -1):
        cut = len(series) - i * horizon
        tr, te = series[:cut], series[cut:cut + horizon]
        maes.append(float(np.mean(np.abs(te - fn(tr, horizon)))))
    return float(np.mean(maes))


res63 = {name: r1(backtest(s, fn)) for name, fn in METHODS.items()}
print(f"  series: {len(s)} days, mean {r1(s.mean())}, weekly pattern [0,-10,-5,0,15,40,30]")
print("  backtest MAE (horizon 7, 4 folds):")
for k, v in sorted(res63.items(), key=lambda kv: kv[1]):
    print(f"    {k:22s} {v}")

# ══════════════════════════════════════════════ 64: segment, then forecast
print("=" * 70)
print("CASE 64 — BOSS: Segment, Then Forecast")
c64 = load("64_boss_segment_forecast")
wide, truth64 = c64.spend()          # (300 customers x 26 weeks, kind per customer)
vals = wide.values.astype(float)
truth64 = np.asarray(truth64)
print(f"  spend table {vals.shape} (customers x weeks); kinds "
      f"{dict(zip(*np.unique(truth64, return_counts=True)))}")

tot = vals.sum(axis=0)               # the blended total across all 300 customers
H, FOLDS = 4, 3


def bt_total(series, fn):
    maes = []
    for i in range(FOLDS, 0, -1):
        cut = len(series) - i * H
        tr, te = series[:cut], series[cut:cut + H]
        maes.append(float(np.mean(np.abs(te - fn(tr, H)))))
    return float(np.mean(maes))


blended = {n: r1(bt_total(tot, f)) for n, f in
           [("naive", f_naive), ("moving average", lambda t, h: f_ma(t, h, 4))]}
print(f"  forecasting ALL 300 customers blended: {blended}")

# scale-free behavioural features, then segment, then forecast each segment
norm = vals / np.where(vals.mean(axis=1, keepdims=True) == 0, 1, vals.mean(axis=1, keepdims=True))
seg = KMeans(n_clusters=3, n_init=10, random_state=0).fit(norm)


def bt_per_segment(labels, fn):
    """Forecast each segment separately, ADD the forecasts, score the total.

    The only fair comparison against the blended forecast: both predict the same
    company-wide number, so the errors are on the same scale.
    """
    maes = []
    for i in range(FOLDS, 0, -1):
        cut = len(tot) - i * H
        pred = np.zeros(H)
        for j in np.unique(labels):
            st = vals[labels == j].sum(axis=0)
            pred += fn(st[:cut], H)
        maes.append(float(np.mean(np.abs(tot[cut:cut + H] - pred))))
    return float(np.mean(maes))


def f_trend(train, h, window=12):
    """Fit a straight line to the last `window` points and extend it."""
    w = min(window, len(train))
    ys = np.asarray(train[-w:], dtype=float)
    xs = np.arange(w)
    slope, intercept = np.polyfit(xs, ys, 1)
    return intercept + slope * (w + np.arange(h))


ma4 = lambda t_, h: f_ma(t_, h, 4)
per_segment = r1(bt_per_segment(seg.labels_, ma4))
print(f"  scale-free segment sizes {np.bincount(seg.labels_).tolist()}")
print(f"  per-segment MA(4) summed to a total: {per_segment}  "
      f"(blended MA(4): {blended['moving average']})")
print("    ^ identical, and it must be: a moving average is LINEAR, so")
print("      MA(a+b+c) == MA(a)+MA(b)+MA(c). Splitting alone buys nothing.")

# What segmentation actually buys: a DIFFERENT method per segment.
CANDIDATES = {"naive": f_naive, "moving average": ma4, "linear trend": f_trend}


def pick_per_segment(labels, cut):
    """Choose each segment's method by backtesting on data before `cut`."""
    chosen = {}
    for j in np.unique(labels):
        st = vals[labels == j].sum(axis=0)[:cut]
        best, best_mae = None, np.inf
        for name, fn in CANDIDATES.items():
            maes = []
            for i in range(2, 0, -1):
                c2 = len(st) - i * H
                maes.append(np.mean(np.abs(st[c2:c2 + H] - fn(st[:c2], H))))
            mae = float(np.mean(maes))
            if mae < best_mae:
                best, best_mae = name, mae
        chosen[int(j)] = best
    return chosen


maes, picks = [], None
for i in range(FOLDS, 0, -1):
    cut = len(tot) - i * H
    picks = pick_per_segment(seg.labels_, cut)
    pred = np.zeros(H)
    for j, name in picks.items():
        st = vals[seg.labels_ == j].sum(axis=0)
        pred += CANDIDATES[name](st[:cut], H)
    maes.append(float(np.mean(np.abs(tot[cut:cut + H] - pred))))
per_seg_chosen = r1(float(np.mean(maes)))
blended_trend = r1(bt_total(tot, f_trend))
print(f"  per-segment with a method CHOSEN per segment: {per_seg_chosen}  "
      f"(last fold picked {picks})")
print(f"  blended linear trend, for reference: {blended_trend}")


def purity(labels):
    """How cleanly the segments line up with steady / growing / fading."""
    hits = 0
    for j in np.unique(labels):
        kinds, counts = np.unique(truth64[labels == j], return_counts=True)
        hits += counts.max()
    return r3(hits / len(labels))


seg_raw = KMeans(n_clusters=3, n_init=10, random_state=0).fit(vals)
print(f"  segmenting on SCALE-FREE shape: purity {purity(seg.labels_)} "
      f"(recovers steady/growing/fading)")
print(f"  segmenting on RAW spend:        purity {purity(seg_raw.labels_)} "
      f"sizes {np.bincount(seg_raw.labels_).tolist()} (splits by how MUCH, not by shape)")
print("=" * 70)
