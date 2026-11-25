"""Figures and the showcase run for SnakeByte[24]. Needs bench.json from benchmark.py."""
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import agentgen as ag
from benchmark import SPEC, TRAIN_END, FIT_THREE, HELD_OUT, stream, held_out_f1

rows = json.load(open("bench.json"))
ARM_LABEL = {"A": "A: 2008 search, 1 recording", "B": "B: 2026 search, 1 recording",
             "C": "C: 2008 search, 3 recordings", "D": "D: 2026 search, 3 recordings"}
COL = {"A": "#7f7f7f", "B": "#1f77b4", "C": "#ff7f0e", "D": "#2ca02c"}

# Figure 1: fitness the search saw vs held-out truth, per arm and budget
budgets = sorted({r["budget"] for r in rows})
fig, axes = plt.subplots(1, len(budgets), figsize=(12, 4.8), sharey=True)
for ax, b in zip(np.atleast_1d(axes), budgets):
    for i, arm in enumerate("ABCD"):
        R = [r for r in rows if r["budget"] == b and r["arm"] == arm]
        v = [r["val"] for r in R]; t = [r["test"] for r in R]
        ax.scatter(np.full(len(v), i - 0.12), v, color=COL[arm], alpha=0.35, s=18, marker="o")
        ax.scatter(np.full(len(t), i + 0.12), t, color=COL[arm], alpha=0.9, s=18, marker="s")
        ax.plot([i - 0.25, i + 0.0], [np.mean(v)] * 2, color=COL[arm], lw=2, alpha=0.5)
        ax.plot([i + 0.0, i + 0.25], [np.mean(t)] * 2, color=COL[arm], lw=3)
    ax.set_xticks(range(4), ["A", "B", "C", "D"])
    ax.set_title(f"budget {b} stream-evaluations")
    ax.grid(axis="y", alpha=0.3)
np.atleast_1d(axes)[0].set_ylabel("F1")
fig.suptitle("Ten seeds per arm. Faint circles: the fitness the search saw. Solid squares: five held-out streams it never saw.\n" + "   ".join(ARM_LABEL.values()), fontsize=9)
fig.tight_layout(); fig.savefig("sb24_bench.png", dpi=140)

# Figure 2: convergence, best fitness vs budget spent (largest budget)
b = budgets[-1]
fig, ax = plt.subplots(figsize=(10, 4.5))
grid = np.linspace(0, b, 120)
for arm in "ABCD":
    curves = []
    for r in (r for r in rows if r["budget"] == b and r["arm"] == arm):
        e = np.array([c[0] for c in r["curve"]]); s = np.array([c[1] for c in r["curve"]])
        curves.append(np.interp(grid, e, s, left=np.nan))
    ax.plot(grid, np.nanmean(curves, 0), color=COL[arm], lw=2, label=ARM_LABEL[arm])
ax.set_xlabel("stream-evaluations spent"); ax.set_ylabel("best fitness so far (mean of 10 seeds)")
ax.grid(alpha=0.3); ax.legend(fontsize=8)
ax.set_title("What each search believes it found (not what holds up: see the held-out figure)")
fig.tight_layout(); fig.savefig("sb24_convergence.png", dpi=140)

# Showcase: the best arm-D run at the largest budget, and a CoastRunners run
D = [r for r in rows if r["arm"] == "D" and r["budget"] == b]
seed = max(D, key=lambda r: r["val"])["seed"]
judge = ag.KnownAnswerJudge([stream(s) for s in FIT_THREE], ag.Split(TRAIN_END))
from benchmark import NO_STOP
show = ag.generate_2026(SPEC, judge, seed=seed, budget=b, term=NO_STOP)
hack_judge = ag.KnownAnswerJudge([stream(s) for s in FIT_THREE], ag.Split(TRAIN_END), score=ag.recall)
hack = ag.generate(SPEC, hack_judge, seed=1, budget=300, term=ag.Termination(fitness_threshold=1.0))

st = stream(HELD_OUT[0])
cache = ag.FeatureCache(st)
pA = ag.run_agent(show.best, cache, ag.Split(TRAIN_END))
pB = ag.run_agent(hack.best, cache, ag.Split(TRAIN_END))
truth = st.onsets[st.onsets >= TRAIN_END]
fig, axes = plt.subplots(2, 1, figsize=(12, 6), sharex=True)
for ax, p, title in ((axes[0], pA, "Showcase agent (arm D)"), (axes[1], pB, "Recall-only fitness (CoastRunners mode)")):
    ax.plot(np.arange(TRAIN_END, 8000), st.channels["A"][TRAIN_END:], lw=0.5, color="0.55")
    for t in truth:
        ax.axvspan(t, t + 40, color="C2", alpha=0.25)
    ax.vlines(p, st.channels["A"].min(), st.channels["A"].max(), color="C3", lw=0.8)
    tp, fp, fn = ag.match(p, truth)
    ax.set_title(f"{title} on held-out stream {HELD_OUT[0]}: {len(p)} reported, {len(truth)} real, "
                 f"F1 {ag.f1(p, truth):.2f}")
axes[1].set_xlabel("sample (second half of the stream; the first half trained the learner)")
fig.tight_layout(); fig.savefig("sb24_detections.png", dpi=140)

# Grid heat map: which cells the best agent used, generation by generation
g = ag.Grid(ag.canonical_model(SPEC).allowed)
M = np.zeros(g.shape())
for (n, v), c in show.cell_visits.items():
    if n in g.rows:
        M[g.rows.index(n), v] += c
fig, ax = plt.subplots(figsize=(9, 8))
ax.imshow(M, cmap="Blues", aspect="auto")
ax.set_yticks(range(len(g.rows)), [f"{r} ({ag.ROW[r].stage})" for r in g.rows], fontsize=8)
ax.set_xticks(range(M.shape[1]), [f"v{i}" for i in range(M.shape[1])])
for i, r in enumerate(g.rows):
    for j, val in enumerate(ag.ROW[r].variants):
        ax.text(j, i, str(val), ha="center", va="center", fontsize=6.5,
                color="white" if M[i, j] > M.max() / 2 else "black")
ax.set_title("The transform grid (rows = transforms, columns = variants)\n"
             "shading = generations the best agent used that cell")
fig.tight_layout(); fig.savefig("sb24_grid.png", dpi=140)

out = {
    "showcase_seed": seed, "showcase_agent": show.best.describe(),
    "showcase_fitness": show.best_score, "showcase_heldout": held_out_f1(show.best),
    "showcase_evals": show.evals, "showcase_distinct": len(show.evaluated),
    "showcase_cost": show.best.cost(),
    "hack_agent": hack.best.describe(), "hack_recall": hack.best_score,
    "hack_heldout_f1": held_out_f1(hack.best), "hack_reason": hack.reason,
    "hack_events_on_101": int(len(pB)), "truth_on_101": int(len(truth)),
    "showcase_f1_on_101": ag.f1(pA, truth), "hack_f1_on_101": ag.f1(pB, truth),
    "translated": ag.translate(show.best), "xml": ag.to_xml(show.best),
    "canonical_allowed": ag.canonical_model(SPEC).allowed,
    "pruned": [r.name for r in ag.ROWS if r.name not in ag.canonical_model(SPEC).allowed],
}
json.dump(out, open("showcase.json", "w"), indent=1)
print(json.dumps({k: v for k, v in out.items() if k not in ("translated", "xml")}, indent=1))
print(out["translated"])
