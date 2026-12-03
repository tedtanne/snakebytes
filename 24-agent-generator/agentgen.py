"""
agentgen: a reverse engineering of US 8,412,646 B2,
"Systems and Methods for Automatic Creation of Agent-Based Systems"
(Tanner Jr., Aldridge, Jorstad; provisional Oct 3 2008, granted Apr 2 2013).

Every public piece maps to the claims. The tag [C#] marks the claim it serves.

    specification --ontology / spreading activation--> canonical model  [C1, C15, C24]
    canonical model --> allowed grid rows --> seeded candidate agents     [C1, C15, C24]
    loop: evaluate fitness -> retain -> add / remove / modify transforms  [C1, C5, C16, C23]
          until a termination criterion                                   [C9-11, C17-18]
    select the optimal agent -> construct it -> translate it              [C24, C25]

Transforms come in the four families the filing names:
    data acquisition (harvest)                                            [C2, C26]
    integration (preprocess, derive, select, standardize, merge)         [C3]
    machine learning (CART, C4.5, MARS, naive Bayes, KNN, K-means,
                      Kohonen SOM, back-propagation net, genetic alg.)    [C4, C26]
    structural (the data-flow graph between them)                        [C22, C27]

Candidates live on a grid: rows are transforms, columns are variants.     [C12-14, C19-21, C28]
"""
from __future__ import annotations

import json
import random
import time
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field, replace
from typing import Callable
from urllib.parse import parse_qs, urlparse

import numpy as np
from sklearn.cluster import KMeans
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import RobustScaler, StandardScaler
from sklearn.tree import DecisionTreeClassifier

import warnings
warnings.filterwarnings("ignore")


# ============================================================================
# 0. Data sources. A harvest transform reads N records from a URI.        [C2]
# ============================================================================

@dataclass
class Stream:
    channels: dict          # channel name -> 1-D signal
    onsets: np.ndarray      # known burst onsets (the answer key)
    burst_len: int = 40


def synthetic_sensor(seed=7, n=8000, n_events=50):
    """Two channels. A carries bursts buried in drift and colored noise.
    B is a decoy: same drift and noise, no bursts. The harvest row decides."""
    rng = np.random.default_rng(seed)
    t = np.arange(n)
    drift = 3.0 * np.sin(2 * np.pi * t / 2500) + np.cumsum(rng.normal(0, 0.03, n))
    def colored(scale):
        e = rng.normal(0, scale, n); y = np.empty(n); acc = 0.0
        for i in range(n):
            acc = 0.6 * acc + e[i]; y[i] = acc
        return y
    a = drift + colored(0.8) + rng.normal(0, 0.6, n)
    b = drift + colored(0.8) + rng.normal(0, 0.6, n)
    onsets = np.sort(rng.choice(np.arange(100, n - 100, 80), n_events, replace=False))
    L = 40
    for o in onsets:
        period = rng.choice([5.0, 6.0, 7.0])
        amp = rng.uniform(1.0, 2.2)
        a[o:o + L] += amp * np.hanning(L) * np.sin(2 * np.pi * np.arange(L) / period)
    return Stream({"A": a, "B": b}, onsets, L)


SOURCES = {"synthetic": synthetic_sensor}

def read_uri(uri: str) -> Stream:
    u = urlparse(uri)
    q = {k: int(v[0]) for k, v in parse_qs(u.query).items()}
    return SOURCES[u.scheme](**q)


# ============================================================================
# 1. Transform library. Each row has a stage, a concept tag for the
#    ontology, a cost weight, and its variants (the grid columns).
# ============================================================================

def _leaky(x, a):
    y = np.empty_like(x); acc = 0.0
    for i, v in enumerate(x):
        acc = (1 - a) * acc + a * v; y[i] = acc
    return y

# --- integration: signal-level preprocessing (pre stage, or inside a branch) ---
def t_detrend(x, p):
    if p == "mean":
        return x - x.mean()
    return x - _leaky(x, float(p))              # high-pass: subtract a slow leaky integrator

def t_moving_avg(x, w):
    return np.convolve(x, np.ones(int(w)) / int(w), mode="same")

def t_leaky(x, a):
    return _leaky(x, float(a))

def t_diff(x, k):
    return np.concatenate([np.zeros(int(k)), x[int(k):] - x[:-int(k)]])

def t_standardize_signal(x, p):
    if p == "std":
        return (x - x.mean()) / (x.std() + 1e-9)
    med = np.median(x)
    return (x - med) / (1.4826 * np.median(np.abs(x - med)) + 1e-9)

# --- integration: derive features from windows (end of every branch) ---
def windows(x, L, stride=10):
    starts = np.arange(0, len(x) - L + 1, stride)
    return starts, np.stack([x[s:s + L] for s in starts])

def f_energy(W, p):     return (W ** 2).mean(1, keepdims=True)
def f_std(W, p):        return W.std(1, keepdims=True)
def f_peak(W, p):       return np.abs(W).max(1, keepdims=True)
def f_zcr(W, p):
    s = np.sign(W - W.mean(1, keepdims=True))
    return (np.abs(np.diff(s, axis=1)) > 0).mean(1, keepdims=True)
def f_kurtosis(W, p):
    c = W - W.mean(1, keepdims=True)
    return (c ** 4).mean(1, keepdims=True) / ((c ** 2).mean(1, keepdims=True) ** 2 + 1e-9)
def f_band(W, period):
    """Power near 1/period cycles per sample (a crude band-pass)."""
    F = np.abs(np.fft.rfft(W * np.hanning(W.shape[1]), axis=1)) ** 2
    freqs = np.fft.rfftfreq(W.shape[1])
    f0 = 1.0 / float(period)
    band = (freqs > f0 * 0.75) & (freqs < f0 * 1.33)
    return np.log1p(F[:, band].sum(1, keepdims=True))


@dataclass(frozen=True)
class Row:
    name: str
    stage: str          # harvest | pre | filter | feature | window | select | scale | learner | post
    variants: tuple
    cost: float
    concepts: tuple
    fn: Callable = None


ROWS = [
    # data acquisition                                                      [C2]
    Row("harvest", "harvest", ("A", "B"), 0.5, ("sensor", "stream")),
    # integration                                                           [C3]
    Row("detrend", "pre", ("mean", 0.001, 0.005, 0.02), 1.0, ("drift",), t_detrend),
    Row("standardize_signal", "pre", ("std", "robust"), 0.3, ("scale",), t_standardize_signal),
    Row("moving_avg", "filter", (3, 5, 9, 17), 0.5, ("noise", "smooth"), t_moving_avg),
    Row("leaky", "filter", (0.05, 0.1, 0.2, 0.5), 0.5, ("noise", "smooth", "memory"), t_leaky),
    Row("diff", "filter", (1, 2, 3), 0.3, ("change",), t_diff),
    Row("window", "window", (20, 40, 60), 0.2, ("event", "segment")),
    Row("energy", "feature", (None,), 0.3, ("energy", "burst"), f_energy),
    Row("std", "feature", (None,), 0.3, ("energy", "variance"), f_std),
    Row("peak", "feature", (None,), 0.3, ("burst",), f_peak),
    Row("zcr", "feature", (None,), 0.3, ("frequency",), f_zcr),
    Row("kurtosis", "feature", (None,), 0.3, ("burst", "shape"), f_kurtosis),
    Row("band", "feature", (4, 6, 10, 20), 0.6, ("frequency", "oscillation"), f_band),
    Row("select_k", "select", (1, 2, 4), 0.3, ("select",)),
    Row("scale", "scale", ("standard", "robust"), 0.2, ("scale",)),
    # machine learning                                                      [C4]
    Row("threshold", "learner", (0.5, 1.0, 1.5, 2.0, 2.5), 0.2, ("rule", "classify")),
    Row("cart", "learner", (2, 4, 8), 1.0, ("classify", "label", "tree")),
    Row("c45", "learner", (2, 4, 8), 1.0, ("classify", "label", "tree")),
    Row("mars", "learner", (2, 4, 8), 1.5, ("classify", "label", "regression")),
    Row("naive_bayes", "learner", (1e-9, 1e-6, 1e-3), 0.5, ("classify", "label", "probability")),
    Row("knn", "learner", (1, 5, 15), 1.0, ("classify", "label", "instance")),
    Row("backprop", "learner", ((8,), (32,), (32, 16)), 3.0, ("classify", "label", "neural")),
    Row("genetic", "learner", (10, 30), 2.5, ("classify", "label", "evolve")),
    Row("kmeans", "learner", (2, 4, 8, 16), 1.0, ("group", "cluster")),
    Row("kohonen", "learner", (3, 5, 7), 2.0, ("group", "cluster", "map")),
    # post-processing of detections
    Row("refractory", "post", (0, 20, 40, 80), 0.2, ("event", "dedupe")),
    # 2008 decoys: no business in a sensor problem; the ontology should prune them
    Row("inverted_hammer", "feature", (None,), 0.3, ("price", "candlestick")),
    Row("tfidf", "feature", (None,), 0.3, ("document", "text")),
]
ROW = {r.name: r for r in ROWS}
FEATURE_FN = {r.name: r.fn for r in ROWS if r.stage == "feature" and r.fn}
STAGE_ROWS = lambda stage, allowed: [r.name for r in ROWS if r.stage == stage and r.name in allowed]


# ============================================================================
# 2. Learners. sklearn where it exists; small honest implementations where it
#    does not (MARS, Kohonen, the GA, label-by-majority for clustering).  [C4]
# ============================================================================

class ClusterLabeler:
    """Unsupervised learner + majority vote of training labels per cluster."""
    def __init__(self, model): self.model = model
    def fit(self, X, y):
        c = self.model.fit_predict(X)
        self.map = {k: int(np.round(y[c == k].mean())) if (c == k).any() else 0 for k in np.unique(c)}
        return self
    def predict(self, X):
        return np.array([self.map.get(k, 0) for k in self.model.predict(X)])

class Kohonen:
    """A small self-organizing map, labeled by majority vote per node."""
    def __init__(self, m, iters=600, seed=0): self.m, self.iters, self.seed = m, iters, seed
    def fit_predict(self, X):
        rng = np.random.default_rng(self.seed); m = self.m
        self.W = X[rng.integers(0, len(X), m * m)].astype(float).copy()
        grid = np.array([(i, j) for i in range(m) for j in range(m)], float)
        for t in range(self.iters):
            x = X[rng.integers(0, len(X))]
            bmu = np.argmin(((self.W - x) ** 2).sum(1))
            lr = 0.5 * (1 - t / self.iters); sig = max(m / 2 * (1 - t / self.iters), 0.5)
            h = np.exp(-((grid - grid[bmu]) ** 2).sum(1) / (2 * sig ** 2))
            self.W += lr * h[:, None] * (x - self.W)
        return self.predict(X)
    def predict(self, X):
        return np.argmin(((X[:, None, :] - self.W[None]) ** 2).sum(2), axis=1)

class MARS:
    """Forward-pass MARS: greedily add hinge pairs max(0, x-t), max(0, t-x)."""
    def __init__(self, max_pairs): self.max_pairs = max_pairs
    def _basis(self, X, terms):
        cols = [np.ones(len(X))]
        for j, t, s in terms:
            cols.append(np.maximum(0, s * (X[:, j] - t)))
        return np.column_stack(cols)
    def fit(self, X, y):
        self.terms = []
        knots = [(j, t) for j in range(X.shape[1]) for t in np.quantile(X[:, j], [.1, .25, .5, .75, .9])]
        for _ in range(self.max_pairs):
            best = None
            for j, t in knots:
                trial = self.terms + [(j, t, 1), (j, t, -1)]
                B = self._basis(X, trial)
                coef, res, *_ = np.linalg.lstsq(B, y, rcond=None)
                sse = ((B @ coef - y) ** 2).sum()
                if best is None or sse < best[0]:
                    best = (sse, trial)
            self.terms = best[1]
        self.coef = np.linalg.lstsq(self._basis(X, self.terms), y, rcond=None)[0]
        return self
    def predict(self, X):
        return (self._basis(X, self.terms) @ self.coef > 0.5).astype(int)

class GeneticLinear:
    """A genetic algorithm evolving a linear decision rule w.x + b > 0."""
    def __init__(self, gens, pop=30, seed=0): self.gens, self.pop, self.seed = gens, pop, seed
    def fit(self, X, y):
        rng = np.random.default_rng(self.seed); d = X.shape[1] + 1
        P = rng.normal(0, 1, (self.pop, d))
        Xb = np.column_stack([X, np.ones(len(X))])
        def f1(w):
            p = Xb @ w > 0; tp = (p & (y == 1)).sum()
            return 2 * tp / max(p.sum() + (y == 1).sum(), 1)
        for _ in range(self.gens):
            fit = np.array([f1(w) for w in P])
            elite = P[np.argsort(fit)[::-1][: self.pop // 3]]
            kids = elite[rng.integers(0, len(elite), self.pop - len(elite))]
            P = np.vstack([elite, kids + rng.normal(0, 0.3, kids.shape)])
        self.w = P[np.argmax([f1(w) for w in P])]
        return self
    def predict(self, X):
        return (np.column_stack([X, np.ones(len(X))]) @ self.w > 0).astype(int)

class Threshold:
    """No learning at all: z-score the first feature, threshold at k."""
    def __init__(self, k): self.k = k
    def fit(self, X, y):
        self.mu, self.sd = X[:, 0].mean(), X[:, 0].std() + 1e-9; return self
    def predict(self, X):
        return ((X[:, 0] - self.mu) / self.sd > self.k).astype(int)

def make_learner(name, v):
    return {
        "threshold":   lambda: Threshold(v),
        "cart":        lambda: DecisionTreeClassifier(criterion="gini", max_depth=v, random_state=0),
        # C4.5 approximated by an entropy-split tree; sklearn has no gain-ratio pruning
        "c45":         lambda: DecisionTreeClassifier(criterion="entropy", max_depth=v, random_state=0),
        "mars":        lambda: MARS(v),
        "naive_bayes": lambda: GaussianNB(var_smoothing=v),
        "knn":         lambda: KNeighborsClassifier(n_neighbors=v),
        "backprop":    lambda: MLPClassifier(hidden_layer_sizes=v, max_iter=600, random_state=0),
        "genetic":     lambda: GeneticLinear(v),
        "kmeans":      lambda: ClusterLabeler(KMeans(n_clusters=v, n_init=4, random_state=0)),
        "kohonen":     lambda: ClusterLabeler(Kohonen(v)),
    }[name]()


# ============================================================================
# 3. Ontology, spreading activation, canonical model                [C1, C15, C24]
# ============================================================================

ONTOLOGY = {
    "sensor": ["stream", "signal", "noise", "drift"], "stream": ["signal"],
    "signal": ["energy", "frequency", "scale", "smooth", "change"],
    "burst": ["event", "energy", "oscillation", "shape"], "event": ["segment", "dedupe"],
    "noise": ["smooth", "memory"], "drift": ["scale"],
    "oscillation": ["frequency"], "energy": ["variance"],
    "labeled": ["label", "classify"], "classify": ["rule", "tree", "probability", "instance",
                                                   "neural", "regression", "evolve", "select"],
    "group": ["cluster", "select"], "cluster": ["neural"],
    "stock": ["price", "candlestick"], "document": ["text"],
}
for _v in [c for vs in ONTOLOGY.values() for c in vs] + [c for r in ROWS for c in r.concepts]:
    ONTOLOGY.setdefault(_v, [])

def spreading_activation(seeds, decay=0.5, steps=3):
    act = {c: 0.0 for c in ONTOLOGY}
    for s in seeds:
        act[s] = 1.0
    for _ in range(steps):
        nxt = dict(act)
        for c, a in act.items():
            for nb in ONTOLOGY[c]:
                nxt[nb] = max(nxt[nb], a * decay)
        act = nxt
    return act

@dataclass
class CanonicalModel:
    task_concepts: list
    activation: dict
    allowed: list

def canonical_model(spec: dict, threshold=0.2) -> CanonicalModel:
    words = spec["task"].lower().replace(",", " ").split()
    seeds = [w for w in words if w in ONTOLOGY]
    act = spreading_activation(seeds)
    allowed = [r.name for r in ROWS if max(act[c] for c in r.concepts) >= threshold]
    if "harvest" not in allowed:
        allowed.insert(0, "harvest")   # a spec always names a data source
    return CanonicalModel(seeds, act, allowed)


# ============================================================================
# 4. The agent: a data-flow graph of transforms.                     [C22, C27]
#
#    harvest -> pre... -> {branch_1: filter... -> feature} ... {branch_k}
#            -> merge -> select? -> scale? -> learner -> post...
#
#    Branches run in parallel off the preprocessed signal and merge into one
#    feature matrix: that fan-out / fan-in is the graph. Rewiring moves a filter
#    between the trunk and a branch, or adds and removes branches.
# ============================================================================

Gene = tuple   # (row_name, variant_index)

@dataclass(frozen=True)
class Agent:
    harvest: Gene
    pre: tuple
    window: Gene
    branches: tuple     # tuple of tuples of genes; each ends with a feature gene
    select: tuple       # () or (gene,)
    scale: tuple        # () or (gene,)
    learner: Gene
    post: tuple

    def genes(self):
        yield self.harvest
        yield from self.pre
        yield self.window
        for b in self.branches:
            yield from b
        yield from self.select
        yield from self.scale
        yield self.learner
        yield from self.post

    def edges(self):
        """Explicit graph: node ids and data-flow edges."""                # [C27]
        nodes, edges = [], []
        def add(g, tag):
            nodes.append((f"{tag}:{g[0]}", g)); return nodes[-1][0]
        prev = add(self.harvest, "h")
        nodes.append(("w:window", self.window))   # a parameter node: sets every branch's window
        for i, g in enumerate(self.pre):
            n = add(g, f"p{i}"); edges.append((prev, n)); prev = n
        trunk = prev
        merge = "merge"; nodes.append((merge, ("merge", 0)))
        for bi, b in enumerate(self.branches):
            p = trunk
            for gi, g in enumerate(b):
                n = add(g, f"b{bi}.{gi}"); edges.append((p, n)); p = n
            edges.append((p, merge))
        prev = merge
        for g in self.select + self.scale:
            n = add(g, g[0]); edges.append((prev, n)); prev = n
        n = add(self.learner, "L"); edges.append((prev, n)); prev = n
        for g in self.post:
            m = add(g, g[0]); edges.append((prev, m)); prev = m
        return nodes, edges

    def cost(self):                                                         # efficiency
        return sum(ROW[n].cost for n, _ in self.genes())

    def describe(self):
        v = lambda g: f"{g[0]}[{ROW[g[0]].variants[g[1]]}]"
        br = " | ".join(" > ".join(v(g) for g in b) for b in self.branches)
        mid = " > ".join(v(g) for g in self.select + self.scale)
        return (f"{v(self.harvest)} > " + "".join(v(g) + " > " for g in self.pre)
                + f"{v(self.window)} > {{ {br} }} > " + (mid + " > " if mid else "")
                + v(self.learner) + "".join(" > " + v(g) for g in self.post))


def valid(a: Agent, allowed=None) -> bool:
    """Preconditions: never build something inoperable."""                 # [C1]
    st = lambda g: ROW[g[0]].stage
    if st(a.harvest) != "harvest" or st(a.window) != "window" or st(a.learner) != "learner":
        return False                       # e.g. never remove the only harvest step
    if any(st(g) != "pre" for g in a.pre) or len({g[0] for g in a.pre}) != len(a.pre):
        return False
    if not (1 <= len(a.branches) <= 4) or len(set(a.branches)) != len(a.branches):
        return False
    for b in a.branches:
        if not b or st(b[-1]) != "feature" or b[-1][0] not in FEATURE_FN:
            return False
        if any(st(g) != "filter" for g in b[:-1]) or len(b) > 3:
            return False
    if len(a.select) > 1 or len(a.scale) > 1 or len(a.post) > 1:
        return False
    if a.select and (st(a.select[0]) != "select" or ROW["select_k"].variants[a.select[0][1]] > len(a.branches)):
        return False
    if a.scale and st(a.scale[0]) != "scale":
        return False
    if a.post and st(a.post[0]) != "post":
        return False
    if allowed is not None and any(g[0] not in allowed for g in a.genes()):
        return False
    return True


# ============================================================================
# 5. Executing an agent: train on the first part of the stream, run on the rest
# ============================================================================

def window_labels(starts, L, onsets, burst_len):
    centers = onsets + burst_len // 2
    lab = np.zeros(len(starts), int)
    for c in centers:
        lab[(starts <= c) & (c < starts + L)] = 1
    return lab

def windows_to_events(starts, L, pred, burst_len, gap):
    events, run = [], []
    for s, p in zip(starts, pred):
        if p:
            run.append(s)
        elif run:
            events.append(int(np.mean(run) + L / 2 - burst_len / 2)); run = []
    if run:
        events.append(int(np.mean(run) + L / 2 - burst_len / 2))
    out, last = [], -10**9
    for e in events:
        if e - last >= gap:
            out.append(e); last = e
    return np.array(out, int)

class FeatureCache:
    """Memoize branch features per (harvest, pre, window, branch). A 2026 habit."""
    def __init__(self, stream): self.stream, self.store = stream, {}
    def features(self, a: Agent):
        L = ROW["window"].variants[a.window[1]]
        cols = []
        for b in a.branches:
            key = (a.harvest, a.pre, a.window, b)
            if key not in self.store:
                x = self.stream.channels[ROW["harvest"].variants[a.harvest[1]]]
                for g in a.pre:
                    x = ROW[g[0]].fn(x, ROW[g[0]].variants[g[1]])
                for g in b[:-1]:
                    x = ROW[g[0]].fn(x, ROW[g[0]].variants[g[1]])
                starts, W = windows(x, L)
                f = b[-1]
                self.store[key] = (starts, FEATURE_FN[f[0]](W, ROW[f[0]].variants[f[1]]))
            starts, F = self.store[key]
            cols.append(F)
        return starts, L, np.hstack(cols)

@dataclass
class Split:
    train_end: int            # samples [0, train_end) train; [train_end, n) evaluate

def run_agent(a: Agent, cache: FeatureCache, split: Split, train_frac=1.0, seed=0):
    """Returns predicted event onsets on the evaluation segment."""
    s = cache.stream
    starts, L, X = cache.features(a)
    y = window_labels(starts, L, s.onsets, s.burst_len)
    tr = starts + L <= split.train_end
    ev = starts >= split.train_end
    tr_idx = np.flatnonzero(tr)
    if train_frac < 1.0:                     # low-fidelity evaluation (2026 mode)
        rng = np.random.default_rng(seed)
        tr_idx = np.sort(rng.choice(tr_idx, max(30, int(len(tr_idx) * train_frac)), replace=False))
    Xtr, ytr, Xev = X[tr_idx], y[tr_idx], X[ev]
    if a.select:
        k = ROW["select_k"].variants[a.select[0][1]]
        sel = SelectKBest(f_classif, k=min(k, X.shape[1])).fit(Xtr, ytr)
        Xtr, Xev = sel.transform(Xtr), sel.transform(Xev)
    if a.scale:
        sc = (StandardScaler if ROW["scale"].variants[a.scale[0][1]] == "standard" else RobustScaler)()
        Xtr, Xev = sc.fit_transform(Xtr), sc.transform(Xev)
    model = make_learner(a.learner[0], ROW[a.learner[0]].variants[a.learner[1]]).fit(Xtr, ytr)
    pred = model.predict(Xev)
    gap = ROW["refractory"].variants[a.post[0][1]] if a.post else 0
    return windows_to_events(starts[ev], L, pred, s.burst_len, gap)


# ============================================================================
# 6. Fitness. Known answers, a third party, or a human.             [C5-8, C16]
#    Plus an efficiency metric: simpler and cheaper wins a tie.
# ============================================================================

def match(pred, truth, tol=30):
    truth = list(truth); tp = 0
    for p in pred:
        hit = next((t for t in truth if abs(p - t) <= tol), None)
        if hit is not None:
            tp += 1; truth.remove(hit)
    return tp, len(pred) - tp, len(truth)

def f1(pred, truth):
    tp, fp, fn = match(pred, truth)
    return 2 * tp / max(2 * tp + fp + fn, 1)

def recall(pred, truth):
    tp, fp, fn = match(pred, truth)
    return tp / max(tp + fn, 1)

class KnownAnswerJudge:
    """Test data with known results.                                       [C6]
    Pass one stream (the 2008 way) or several (2026: score is the mean over
    independent recordings, so the search cannot overfit one of them). Each
    stream scored costs one unit of the evaluation budget."""
    def __init__(self, stream, split, score=f1):
        streams = stream if isinstance(stream, (list, tuple)) else [stream]
        self.caches = [FeatureCache(s) for s in streams]
        self.split, self.score, self.units = split, score, len(streams)
        self.truths = [s.onsets[s.onsets >= split.train_end] for s in streams]
    def __call__(self, a, train_frac=1.0, seed=0):
        return float(np.mean([self.score(run_agent(a, c, self.split, train_frac, seed), t)
                              for c, t in zip(self.caches, self.truths)]))

class ThirdPartyJudge:
    """Live data, no answer key: compare against a third party's result.   [C7]
    The third party here is another agent (the filing allows that too)."""
    def __init__(self, stream, split, reference: Callable):
        self.cache, self.split = FeatureCache(stream), split
        self.reference_events = reference(stream, split)
    def __call__(self, a, train_frac=1.0, seed=0):
        return f1(run_agent(a, self.cache, self.split, train_frac, seed), self.reference_events)

class HumanJudge:
    """A human operator grades the detections.                             [C8]
    `ask` gets the agent description and its events, returns a score in [0,1].
    Default asks on the terminal; tests pass a stand-in."""
    def __init__(self, stream, split, ask: Callable = None):
        self.cache, self.split = FeatureCache(stream), split
        self.ask = ask or (lambda desc, ev: float(input(f"{desc}\n{len(ev)} events. Score 0-1: ")))
    def __call__(self, a, train_frac=1.0, seed=0):
        return float(self.ask(a.describe(), run_agent(a, self.cache, self.split, train_frac, seed)))

def fitness(score, a: Agent, efficiency=0.004):
    return score - efficiency * a.cost()


# ============================================================================
# 7. The grid and its moves                         [C1, C12-14, C19-22, C27-28]
# ============================================================================

class Grid:
    """Rows = transforms, columns = variants. An agent is a set of cells plus
    the wiring between them. Every mutation is a move on this grid."""
    def __init__(self, allowed):
        self.allowed = list(allowed)
        self.rows = [r.name for r in ROWS if r.name in self.allowed]
    def shape(self):
        return len(self.rows), max(len(ROW[r].variants) for r in self.rows)
    def cells(self, a: Agent):
        return {(self.rows.index(n), v) for n, v in a.genes() if n in self.rows}

def _rand_gene(name, rng):
    return (name, rng.randrange(len(ROW[name].variants)))

def _map_genes(a: Agent, f):
    return Agent(f(a.harvest), tuple(map(f, a.pre)), f(a.window),
                 tuple(tuple(map(f, b)) for b in a.branches),
                 tuple(map(f, a.select)), tuple(map(f, a.scale)), f(a.learner), tuple(map(f, a.post)))

def move_column(a: Agent, rng, allowed):
    """Traverse a column: same transform, different variant.          [C13, C20]"""
    genes = [g for g in a.genes() if len(ROW[g[0]].variants) > 1]
    tgt = rng.choice(genes); new = _rand_gene(tgt[0], rng); done = [False]
    def f(g):
        if g == tgt and not done[0]:
            done[0] = True; return new
        return g
    return _map_genes(a, f)

def move_row(a: Agent, rng, allowed):
    """Traverse a row: replace one transform with another of its stage. [C14, C21]"""
    tgt = rng.choice(list(a.genes())); stage = ROW[tgt[0]].stage
    options = [n for n in STAGE_ROWS(stage, allowed) if n != tgt[0]]
    if not options:
        return a
    new = _rand_gene(rng.choice(options), rng); done = [False]
    def f(g):
        if g == tgt and not done[0]:
            done[0] = True; return new
        return g
    return _map_genes(a, f)

def add_transform(a: Agent, rng, allowed):
    """Add a transform: a branch, a filter, a trunk step, select, scale, post. [C1]"""
    kind = rng.choice(["branch", "filter", "pre", "select", "scale", "post"])
    if kind == "branch":
        return replace(a, branches=a.branches + ((_rand_gene(rng.choice(STAGE_ROWS("feature", allowed)), rng),),))
    if kind == "filter" and STAGE_ROWS("filter", allowed):
        i = rng.randrange(len(a.branches)); b = a.branches[i]
        b2 = (_rand_gene(rng.choice(STAGE_ROWS("filter", allowed)), rng),) + b
        return replace(a, branches=a.branches[:i] + (b2,) + a.branches[i + 1:])
    if kind == "pre" and STAGE_ROWS("pre", allowed):
        return replace(a, pre=a.pre + (_rand_gene(rng.choice(STAGE_ROWS("pre", allowed)), rng),))
    if kind in ("select", "scale", "post"):
        rows = STAGE_ROWS(kind, allowed)
        if rows:
            return replace(a, **{kind: (_rand_gene(rows[0], rng),)})
    return a

def remove_transform(a: Agent, rng, allowed):
    """Remove a transform.                                                  [C1]"""
    kind = rng.choice(["branch", "filter", "pre", "select", "scale", "post"])
    if kind == "branch" and len(a.branches) > 1:
        i = rng.randrange(len(a.branches)); return replace(a, branches=a.branches[:i] + a.branches[i + 1:])
    if kind == "filter":
        idx = [i for i, b in enumerate(a.branches) if len(b) > 1]
        if idx:
            i = rng.choice(idx); b = a.branches[i]
            return replace(a, branches=a.branches[:i] + (b[1:],) + a.branches[i + 1:])
    if kind == "pre" and a.pre:
        i = rng.randrange(len(a.pre)); return replace(a, pre=a.pre[:i] + a.pre[i + 1:])
    if kind in ("select", "scale", "post") and getattr(a, kind):
        return replace(a, **{kind: ()})
    return a

def rewire(a: Agent, rng, allowed):
    """Change the data flow: move a filter from one branch to another, or
    duplicate a branch's feature onto a differently filtered path.     [C22, C27]"""
    if len(a.branches) > 1:
        src = [i for i, b in enumerate(a.branches) if len(b) > 1]
        if src:
            i = rng.choice(src); j = rng.choice([k for k in range(len(a.branches)) if k != i])
            filt, bi, bj = a.branches[i][0], a.branches[i][1:], (a.branches[i][0],) + a.branches[j]
            br = list(a.branches); br[i], br[j] = bi, bj
            return replace(a, branches=tuple(br))
    b = rng.choice(a.branches)
    if STAGE_ROWS("filter", allowed):
        return replace(a, branches=a.branches + ((_rand_gene(rng.choice(STAGE_ROWS("filter", allowed)), rng), b[-1]),))
    return a

MOVES = [move_column, move_row, add_transform, remove_transform, rewire]

def mutate(a: Agent, rng, allowed, tries=20):
    for _ in range(tries):
        b = rng.choice(MOVES)(a, rng, allowed)
        if b != a and valid(b, allowed):
            return b
    return a

def seed_agent(cm: CanonicalModel, rng) -> Agent:
    """A priori expert rules seed the store (FIG. 4, step 430): a harvest,
    one sensible preprocessing step, one or two features, a learner."""
    al = cm.allowed
    pick = lambda stage: _rand_gene(rng.choice(STAGE_ROWS(stage, al)), rng)
    feats = STAGE_ROWS("feature", al)
    br = tuple((_rand_gene(f, rng),) for f in rng.sample(feats, k=min(len(feats), rng.choice([1, 2]))))
    return Agent(harvest=pick("harvest"),
                 pre=(pick("pre"),) if STAGE_ROWS("pre", al) else (),
                 window=pick("window"), branches=br, select=(), scale=(),
                 learner=pick("learner"), post=())


# ============================================================================
# 8. The generator (FIG. 3, FIG. 4)                       [C1, C9-11, C15-18, C23]
# ============================================================================

@dataclass
class Termination:
    fitness_threshold: float = 0.97      # [C9, C17]
    min_change: float = 1e-3             # [C10, C18] ... over `patience` generations
    patience: int = 15
    max_iterations: int = 60             # [C11]

@dataclass
class Run:
    best: Agent
    best_score: float
    original: Agent
    reason: str
    history: list = field(default_factory=list)   # (gen, evals, best_score, mean_score, best_fitness)
    evaluated: dict = field(default_factory=dict)  # agent -> score (full fidelity)
    evals: float = 0.0                              # full-evaluation equivalents
    cell_visits: dict = field(default_factory=dict)

def generate(spec, judge, term=Termination(), pop=24, elites=4, budget=None,
             seed=0, efficiency=0.004, log=None, mutator=None) -> Run:
    """The 2008 loop, as claimed: seed, evaluate, retain, mutate, terminate.
    `mutator(parent, rng, allowed, run)` replaces the grid mutation if given
    (see claude_mutator below); the default is the plain grid move."""
    rng = random.Random(seed)
    cm = canonical_model(spec)
    run = Run(None, -1, None, "")
    propose = (lambda p: mutator(p, rng, cm.allowed, run)) if mutator else (lambda p: mutate(p, rng, cm.allowed))
    def score(a):
        if a not in run.evaluated:
            run.evaluated[a] = judge(a); run.evals += getattr(judge, "units", 1)
        return run.evaluated[a]
    population = []
    while len(population) < pop:
        a = seed_agent(cm, rng)
        if valid(a, cm.allowed) and a not in population:
            population.append(a)
    run.original = population[0]               # keep the original so it can be rebuilt
    last_best, stall = -1, 0
    for gen in range(term.max_iterations):
        ranked = sorted(population, key=lambda a: fitness(score(a), a, efficiency), reverse=True)
        top = ranked[0]
        if run.best is None or fitness(score(top), top, efficiency) > fitness(run.best_score, run.best, efficiency):
            run.best, run.best_score = top, score(top)
        run.history.append((gen, run.evals, run.best_score, float(np.mean([score(a) for a in ranked])),
                            fitness(run.best_score, run.best, efficiency)))
        for c in top.genes():
            run.cell_visits[c] = run.cell_visits.get(c, 0) + 1
        if log: log(run.history[-1], top)
        if run.best_score >= term.fitness_threshold:
            run.reason = "fitness threshold"; break
        stall = stall + 1 if run.best_score - last_best < term.min_change else 0
        last_best = max(last_best, run.best_score)
        if stall >= term.patience:
            run.reason = "fitness change below threshold"; break
        if budget and run.evals >= budget:
            run.reason = "evaluation budget"; break
        nxt = ranked[:elites]                       # retain high performers
        tries = 0
        while len(nxt) < pop:
            parent = rng.choice(ranked[: pop // 2])
            child = propose(parent)
            tries += 1
            fresh = child not in run.evaluated or tries > 50 * pop   # prefer unseen agents
            if child not in nxt and fresh:
                nxt.append(child)
        population = nxt
    else:
        run.reason = "iteration limit"
    return run


# ============================================================================
# 9. The 2026 coat of paint: same grid, same moves, same judge, smarter search
#    - surrogate model screens proposed mutations before paying for them
#    - successive halving: cheap low-fidelity evals first, promote the best
#    - islands over independent grid regions (the filing says: parallel)
# ============================================================================

def encode(a: Agent, vocab):
    v = np.zeros(len(vocab))
    for g in a.genes():
        if g in vocab: v[vocab[g]] += 1
    return np.concatenate([v, [len(a.branches), len(a.pre), a.cost()]])

def generate_2026(spec, judge, term=Termination(), pop=24, elites=4, budget=None,
                  seed=0, efficiency=0.004, proposals=8, low_frac=0.3, promote=0.35,
                  regions=None, log=None) -> Run:
    from sklearn.ensemble import RandomForestRegressor
    rng = random.Random(seed)
    cm = canonical_model(spec)
    allowed = cm.allowed if regions is None else [r for r in cm.allowed
                                                  if ROW[r].stage != "learner" or r in regions]
    cm = CanonicalModel(cm.task_concepts, cm.activation, allowed)
    vocab = {(r.name, j): i for i, (r, j) in enumerate(
        (r, j) for r in ROWS for j in range(len(r.variants)))}
    run = Run(None, -1, None, "")
    low = {}
    def full(a):
        if a not in run.evaluated:
            run.evaluated[a] = judge(a); run.evals += getattr(judge, "units", 1)
        return run.evaluated[a]
    def cheap(a):
        if a not in low and a not in run.evaluated:
            low[a] = judge(a, train_frac=low_frac, seed=seed); run.evals += low_frac * getattr(judge, "units", 1)
        return run.evaluated.get(a, low.get(a))
    surrogate = None
    population = []
    while len(population) < pop:
        a = seed_agent(cm, rng)
        if valid(a, allowed) and a not in population:
            population.append(a)
    run.original = population[0]
    for a in population:
        full(a)
    last_best, stall = -1, 0
    for gen in range(term.max_iterations):
        ranked = sorted(population, key=lambda a: fitness(full(a), a, efficiency), reverse=True)
        top = ranked[0]
        if run.best is None or fitness(full(top), top, efficiency) > fitness(run.best_score, run.best, efficiency):
            run.best, run.best_score = top, full(top)
        run.history.append((gen, run.evals, run.best_score, float(np.mean([full(a) for a in ranked])),
                            fitness(run.best_score, run.best, efficiency)))
        for c in top.genes():
            run.cell_visits[c] = run.cell_visits.get(c, 0) + 1
        if log: log(run.history[-1], top)
        if run.best_score >= term.fitness_threshold:
            run.reason = "fitness threshold"; break
        stall = stall + 1 if run.best_score - last_best < term.min_change else 0
        last_best = max(last_best, run.best_score)
        if stall >= term.patience:
            run.reason = "fitness change below threshold"; break
        if budget and run.evals >= budget:
            run.reason = "evaluation budget"; break
        # refit the surrogate on everything seen at full fidelity
        seen = list(run.evaluated.items())
        if len(seen) >= 20 and gen % 2 == 0:
            X = np.array([encode(a, vocab) for a, _ in seen]); y = np.array([s for _, s in seen])
            surrogate = RandomForestRegressor(n_estimators=40, min_samples_leaf=2,
                                              random_state=seed).fit(X, y)
        # propose children: each slot draws `proposals` mutants, surrogate picks one
        children = []
        while len(children) < pop - elites:
            parent = rng.choice(ranked[: pop // 2])
            # ordered de-duplication: a set's order depends on PYTHONHASHSEED, a list's does not
            cands = list(dict.fromkeys(c for c in (mutate(parent, rng, allowed) for _ in range(proposals))
                                       if c not in children))
            unseen = [c for c in cands if c not in run.evaluated and c not in low]
            cands = unseen or cands                  # prefer agents not yet paid for
            if not cands:
                continue
            if surrogate is not None and rng.random() > 0.2:
                pred = surrogate.predict(np.array([encode(c, vocab) for c in cands]))
                child = cands[int(np.argmax(pred))]
            else:
                child = rng.choice(cands)
            children.append(child)
        # successive halving: everyone gets a cheap look, the best fraction a full one
        for c in children:
            cheap(c)
        k = max(2, int(len(children) * promote))
        promoted = sorted(children, key=lambda c: cheap(c), reverse=True)[:k]
        for c in promoted:
            full(c)
        population = ranked[:elites] + promoted + [p for p in ranked[elites:] if p not in promoted]
        population = sorted(population, key=lambda a: fitness(full(a), a, efficiency), reverse=True)[:pop]
    else:
        run.reason = "iteration limit"
    return run

REGIONS = {   # independent regions of the learner rows, searched in parallel
    "trees_and_rules": ["threshold", "cart", "c45", "mars"],
    "probability_and_instance": ["naive_bayes", "knn", "kmeans"],
    "neural_and_evolutionary": ["backprop", "genetic", "kohonen"],
}

def _island(args):
    spec, uri, train_end, region, seed, budget = args
    judge = KnownAnswerJudge(read_uri(uri), Split(train_end))
    r = generate_2026(spec, judge, budget=budget, seed=seed, regions=REGIONS[region],
                      term=Termination(fitness_threshold=1.01, max_iterations=200, patience=200))
    return region, r.best, r.best_score, r.evals

def islands(spec, uri, train_end, seed=0, budget=300, workers=3):
    """Run each grid region as its own search, in parallel processes, then keep the best."""
    from concurrent.futures import ProcessPoolExecutor
    jobs = [(spec, uri, train_end, reg, seed, budget / len(REGIONS)) for reg in REGIONS]
    with ProcessPoolExecutor(max_workers=workers) as ex:
        results = list(ex.map(_island, jobs))
    return max(results, key=lambda r: fitness(r[2], r[1])), results


# ============================================================================
# 10. Construct, store, translate                               [C1, C15, C24, C25]
# ============================================================================

def to_json(a: Agent) -> str:
    return json.dumps({k: getattr(a, k) for k in a.__dataclass_fields__})

def from_json(s: str) -> Agent:
    d = json.loads(s)
    t = lambda g: (g[0], g[1])
    return Agent(t(d["harvest"]), tuple(map(t, d["pre"])), t(d["window"]),
                 tuple(tuple(map(t, b)) for b in d["branches"]), tuple(map(t, d["select"])),
                 tuple(map(t, d["scale"])), t(d["learner"]), tuple(map(t, d["post"])))

def to_xml(a: Agent) -> str:
    """The filing's XML intermediate representation, as a graph.        [C25]"""
    root = ET.Element("agent", {"patent": "US8412646"})
    nodes, edges = a.edges()
    for nid, (name, vi) in nodes:
        attrs = {"id": nid, "transform": name}
        if name != "merge":
            attrs.update(stage=ROW[name].stage, variant=str(vi), value=repr(ROW[name].variants[vi]))
        ET.SubElement(root, "node", attrs)
    for s, d in edges:
        ET.SubElement(root, "edge", {"from": s, "to": d})
    return ET.tostring(root, encoding="unicode")

def from_xml(s: str) -> Agent:
    root = ET.fromstring(s)
    g = {n.get("id"): (n.get("transform"), int(n.get("variant", 0))) for n in root.iter("node")}
    ids = list(g)
    pick = lambda pre: tuple(g[i] for i in ids if i.startswith(pre))
    branches = {}
    for i in ids:
        if i.startswith("b"):
            bi = int(i[1:].split(".")[0]); branches.setdefault(bi, []).append(g[i])
    one = lambda name: tuple(g[i] for i in ids if i.endswith(":" + name) and not i.startswith(("b", "p", "h")))
    return Agent(pick("h:")[0], pick("p"), pick("w:")[0],
                 tuple(tuple(b) for _, b in sorted(branches.items())),
                 one("select_k"), one("scale"), pick("L:")[0], one("refractory"))

def translate(a: Agent, fn="build_agent") -> str:
    """Emit standalone Python: the 2026 version of compiling to a bean.  [C25]"""
    v = lambda g: repr(ROW[g[0]].variants[g[1]])
    L = ROW["window"].variants[a.window[1]]
    out = [
        "import numpy as np",
        "import agentgen as ag",
        "",
        f"# US 8,412,646 agent: {a.describe()}",
        f"def {fn}(stream, train_end):",
        f"    x = stream.channels[{v(a.harvest)}]",
    ]
    for g in a.pre:
        out.append(f"    x = ag.t_{g[0]}(x, {v(g)})")
    out.append("    cols = []")
    for b in a.branches:
        out.append("    z = x")
        for g in b[:-1]:
            out.append(f"    z = ag.t_{g[0]}(z, {v(g)})")
        out.append(f"    starts, W = ag.windows(z, {L})")
        out.append(f"    cols.append(ag.f_{b[-1][0]}(W, {v(b[-1])}))")
    out += [
        "    X = np.hstack(cols)",
        f"    y = ag.window_labels(starts, {L}, stream.onsets, stream.burst_len)",
        f"    tr, ev = starts + {L} <= train_end, starts >= train_end",
        "    Xtr, ytr, Xev = X[tr], y[tr], X[ev]",
    ]
    if a.select:
        out += [f"    sel = ag.SelectKBest(ag.f_classif, k=min({v(a.select[0])}, X.shape[1])).fit(Xtr, ytr)",
                "    Xtr, Xev = sel.transform(Xtr), sel.transform(Xev)"]
    if a.scale:
        cls = "StandardScaler" if ROW["scale"].variants[a.scale[0][1]] == "standard" else "RobustScaler"
        out += [f"    sc = ag.{cls}()", "    Xtr, Xev = sc.fit_transform(Xtr), sc.transform(Xev)"]
    gap = ROW["refractory"].variants[a.post[0][1]] if a.post else 0
    out += [
        f"    model = ag.make_learner({a.learner[0]!r}, {v(a.learner)}).fit(Xtr, ytr)",
        f"    return ag.windows_to_events(starts[ev], {L}, model.predict(Xev), stream.burst_len, {gap})",
    ]
    return "\n".join(out)


# ============================================================================
# 11. A language model as the mutation operator (2026)
#     Claude proposes the next agent; the grid bounds it, valid() gates it,
#     and the same judge scores it. Needs the `anthropic` package and an API
#     key; llm_generate.py runs it. Nothing else in this file needs a network.
# ============================================================================

def _gene_schema(rows):
    return {"type": "object", "additionalProperties": False, "required": ["row", "variant"],
            "properties": {"row": {"type": "string", "enum": sorted(rows)},
                           "variant": {"type": "integer"}}}

def agent_schema(allowed):
    """JSON schema for one agent, rows restricted to the allowed grid rows."""
    g = lambda stage: _gene_schema([n for n in allowed if ROW[n].stage == stage] or ["harvest"])
    arr = lambda item: {"type": "array", "items": item}
    branch_gene = _gene_schema([n for n in allowed if ROW[n].stage in ("filter", "feature")])
    return {"type": "object", "additionalProperties": False,
            "required": ["harvest", "pre", "window", "branches", "select", "scale", "learner", "post"],
            "properties": {"harvest": g("harvest"), "pre": arr(g("pre")), "window": g("window"),
                           "branches": arr(arr(branch_gene)), "select": arr(g("select")),
                           "scale": arr(g("scale")), "learner": g("learner"), "post": arr(g("post"))}}

def _agent_from_obj(d) -> Agent:
    t = lambda x: (x["row"], int(x["variant"]))
    return Agent(t(d["harvest"]), tuple(map(t, d["pre"])), t(d["window"]),
                 tuple(tuple(map(t, b)) for b in d["branches"]), tuple(map(t, d["select"])),
                 tuple(map(t, d["scale"])), t(d["learner"]), tuple(map(t, d["post"])))

LLM_SYSTEM = """You mutate signal-processing agents for a burst detector. An agent is a data-flow graph:
harvest -> pre steps -> window -> 1 to 4 parallel branches (0-2 filters then exactly one feature, last)
-> optional select_k -> optional scale -> one learner -> optional refractory post step.
Every gene is a grid cell: a row (a transform) and a variant index into that row's column list.
At most one select, one scale, one post; no repeated pre rows; no duplicate branches;
select_k may not keep more features than there are branches.
Fitness is F1 against known burst onsets minus a small cost penalty for every transform.
Propose ONE agent you expect to score higher than the parent. Change one to three things."""

def llm_propose(a: Agent, allowed, run=None, client=None, model="claude-opus-5-5", effort="low"):
    """Ask Claude for one modified agent. Returns the proposal, or None if it
    refused, ran out of tokens, or proposed something valid() rejects."""
    grid = {n: {"stage": ROW[n].stage, "variants": [repr(v) for v in ROW[n].variants]} for n in allowed}
    seen = sorted(run.evaluated.items(), key=lambda kv: -kv[1])[:8] if run else []
    leaderboard = "\n".join(f"{s:.3f}  {x.describe()}" for x, s in seen) or "(none yet)"
    prompt = (f"Grid (row -> stage, variants by index):\n{json.dumps(grid)}\n\n"
              f"Best agents scored so far (F1, agent):\n{leaderboard}\n\n"
              f"Parent agent: {a.describe()}\nParent as genes: {to_json(a)}\n\n"
              "Return the modified agent.")
    msg = client.messages.create(
        model=model, max_tokens=16000, system=LLM_SYSTEM,
        output_config={"effort": effort,
                       "format": {"type": "json_schema", "schema": agent_schema(allowed)}},
        messages=[{"role": "user", "content": prompt}])
    if msg.stop_reason in ("refusal", "max_tokens"):
        return None
    text = next((b.text for b in msg.content if b.type == "text"), None)
    try:
        b = _agent_from_obj(json.loads(text))
    except (TypeError, ValueError, KeyError, IndexError):
        return None
    if any(not 0 <= v < len(ROW[n].variants) for n, v in b.genes() if n in ROW):
        return None
    return b if valid(b, allowed) else None

def claude_mutator(client, model="claude-opus-5-5", rate=0.5, effort="low", stats=None):
    """A mutator for generate(): with probability `rate` Claude proposes the
    child, otherwise (or when Claude's proposal is invalid or unchanged) the
    plain grid move does. `stats` counts what happened."""
    stats = stats if stats is not None else {}
    for k in ("llm_calls", "llm_accepted", "llm_rejected", "grid"):
        stats.setdefault(k, 0)
    def mutator(parent, rng, allowed, run):
        if rng.random() < rate:
            stats["llm_calls"] += 1
            b = llm_propose(parent, allowed, run, client, model, effort)
            if b is not None and b != parent:
                stats["llm_accepted"] += 1
                return b
            stats["llm_rejected"] += 1
        stats["grid"] += 1
        return mutate(parent, rng, allowed)
    return mutator


# ============================================================================
# 12. Run it: python agentgen.py  (offline, a few seconds)
# ============================================================================

if __name__ == "__main__":
    SPEC = {"task": "detect burst events in a noisy sensor stream with drift using labeled history"}
    TRAIN_END = 4000
    cm = canonical_model(SPEC)
    print("canonical model seeds:", cm.task_concepts)
    print("pruned by the ontology:", [r.name for r in ROWS if r.name not in cm.allowed])
    judge = KnownAnswerJudge([read_uri(f"synthetic://sensor?seed={s}&n=8000") for s in (7, 8, 9)],
                             Split(TRAIN_END))
    held_out = [read_uri(f"synthetic://sensor?seed={s}&n=8000") for s in (101, 102, 103)]
    def heldout_f1(a):
        return float(np.mean([f1(run_agent(a, FeatureCache(st), Split(TRAIN_END)),
                                 st.onsets[st.onsets >= TRAIN_END]) for st in held_out]))
    term = Termination(fitness_threshold=1.01, patience=10**6, max_iterations=400)
    for name, fn in (("2008", generate), ("2026", generate_2026)):
        t = time.time()
        r = fn(SPEC, judge, seed=1, budget=300, term=term)
        print(f"\n{name} search: fitness {r.best_score:.3f}  held-out F1 {heldout_f1(r.best):.3f}  "
              f"{len(r.evaluated)} agents  {time.time() - t:.0f}s  ({r.reason})")
        print("  ", r.best.describe())
    print("\ntranslated to Python:\n")
    print(translate(r.best))
