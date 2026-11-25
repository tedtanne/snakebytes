"""Verify the coat of paint.

Four arms, equal budgets (one unit = training and scoring one agent on one
stream), ten search seeds each, judged on five held-out streams nobody saw:

  A  2008 search  + 2008 fitness (one recording with known answers)
  B  2026 search  + 2008 fitness
  C  2008 search  + 2026 fitness (mean over three independent recordings)
  D  2026 search  + 2026 fitness

That separates "a smarter search" from "a more honest fitness function".
"""
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import agentgen as ag

SPEC = {"task": "detect burst events in a noisy sensor stream with drift using labeled history"}
TRAIN_END = 4000
FIT_ONE = [7]
FIT_THREE = [7, 8, 9]
HELD_OUT = [101, 102, 103, 104, 105]
NO_STOP = ag.Termination(fitness_threshold=1.01, patience=10**6, max_iterations=400)
stream = lambda s: ag.read_uri(f"synthetic://sensor?seed={s}&n=8000")

def held_out_f1(agent):
    out = []
    for s in HELD_OUT:
        st = stream(s)
        pred = ag.run_agent(agent, ag.FeatureCache(st), ag.Split(TRAIN_END))
        out.append(ag.f1(pred, st.onsets[st.onsets >= TRAIN_END]))
    return float(np.mean(out))

ARMS = {"A": ("2008", FIT_ONE), "B": ("2026", FIT_ONE),
        "C": ("2008", FIT_THREE), "D": ("2026", FIT_THREE)}

def one(args):
    arm, seed, budget = args
    mode, fit_streams = ARMS[arm]
    judge = ag.KnownAnswerJudge([stream(s) for s in fit_streams], ag.Split(TRAIN_END))
    fn = ag.generate if mode == "2008" else ag.generate_2026
    t = time.time()
    r = fn(SPEC, judge, seed=seed, budget=budget, term=NO_STOP)
    return {"arm": arm, "seed": seed, "budget": budget, "val": r.best_score,
            "test": held_out_f1(r.best), "evals": r.evals, "secs": time.time() - t,
            "agent": r.best.describe(), "learner": r.best.learner[0],
            "distinct_agents": len(r.evaluated),
            "curve": [(h[1], h[2]) for h in r.history]}

if __name__ == "__main__":
    n_seeds = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    budgets = [int(b) for b in sys.argv[2].split(",")] if len(sys.argv) > 2 else [300, 900]
    jobs = [(a, s, b) for b in budgets for s in range(1, n_seeds + 1) for a in ARMS]
    with ProcessPoolExecutor(max_workers=2) as ex:
        rows = list(ex.map(one, jobs))
    json.dump(rows, open("bench.json", "w"))
    for b in budgets:
        for a, (mode, fs) in ARMS.items():
            R = [r for r in rows if r["budget"] == b and r["arm"] == a]
            v = np.array([r["val"] for r in R]); t = np.array([r["test"] for r in R])
            print(f"budget {b:4d}  {a} ({mode} search, {len(fs)} fit stream{'s' if len(fs) > 1 else ''}): "
                  f"fitness {v.mean():.3f} ± {v.std():.3f}  held-out {t.mean():.3f} ± {t.std():.3f}  "
                  f"gap {v.mean() - t.mean():+.3f}  agents {np.mean([r['distinct_agents'] for r in R]):.0f}  "
                  f"secs {np.mean([r['secs'] for r in R]):.1f}")
