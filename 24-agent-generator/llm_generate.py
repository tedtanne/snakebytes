"""SnakeByte[24], with Claude as the mutation operator.

Claude does NOT do the genetic programming here. The GP loop is the same
code as agentgen.generate(): code seeds the population, code scores every
agent (judge + scikit-learn), code selects and keeps the elites, code decides
when to stop. Claude is only the mutation operator, and only for about half
the children: a coin flip per child picks Claude or a random grid move.
Claude sees the grid, the parent and the best agents scored so far, and
returns one edited agent graph. valid() gates it; an invalid, unchanged or
refused proposal is replaced by a random grid move. No crossover is used.
Then the same seed is run with the plain grid search (no Claude) to compare.

    pip install -r requirements.txt
    python llm_generate.py

This one needs an Anthropic API key. Insert it below, or export
ANTHROPIC_API_KEY (the environment variable wins). A run is about 40 calls
to claude-opus-5-5 at low effort.
"""
import os
import sys
import time

import numpy as np

import agentgen as ag

ANTHROPIC_API_KEY = "INSERT_YOUR_ANTHROPIC_API_KEY_HERE"   # <-- insert your key here

MODEL = "claude-opus-5-5"
SPEC = {"task": "detect burst events in a noisy sensor stream with drift using labeled history"}
TRAIN_END = 4000
SEED = 1
POP, GENERATIONS = 12, 8


def heldout_f1(agent, seeds=(101, 102, 103)):
    out = []
    for s in seeds:
        st = ag.read_uri(f"synthetic://sensor?seed={s}&n=8000")
        pred = ag.run_agent(agent, ag.FeatureCache(st), ag.Split(TRAIN_END))
        out.append(ag.f1(pred, st.onsets[st.onsets >= TRAIN_END]))
    return float(np.mean(out))


if __name__ == "__main__":
    key = os.environ.get("ANTHROPIC_API_KEY") or ANTHROPIC_API_KEY
    if not key or key.startswith("INSERT_"):
        sys.exit("No API key. Insert your Anthropic API key at the top of llm_generate.py "
                 "or export ANTHROPIC_API_KEY.")
    import anthropic
    client = anthropic.Anthropic(api_key=key)

    judge = ag.KnownAnswerJudge([ag.read_uri(f"synthetic://sensor?seed={s}&n=8000") for s in (7, 8, 9)],
                                ag.Split(TRAIN_END))
    term = ag.Termination(fitness_threshold=1.01, patience=10**6, max_iterations=GENERATIONS)
    log = lambda h, top: print(f"  gen {h[0]:2d}  evals {h[1]:5.0f}  best F1 {h[2]:.3f}  mean {h[3]:.3f}")

    stats = {}
    print(f"Claude ({MODEL}) as the mutation operator:")
    t = time.time()
    try:
        llm = ag.generate(SPEC, judge, pop=POP, seed=SEED, term=term, log=log,
                          mutator=ag.claude_mutator(client, MODEL, rate=0.5, stats=stats))
    except anthropic.AuthenticationError:
        sys.exit("The API rejected that key. Check the key at the top of llm_generate.py.")
    except anthropic.APIConnectionError:
        sys.exit("Could not reach the Anthropic API. Check your network connection.")
    llm_secs = time.time() - t

    print("\nPlain grid mutation, same seed and budget:")
    t = time.time()
    grid = ag.generate(SPEC, judge, pop=POP, seed=SEED, term=term, log=log)
    grid_secs = time.time() - t

    print(f"\nWho made the children in the Claude run: Claude {stats['llm_accepted']}, "
          f"random grid moves {stats['grid']} "
          f"(including {stats['llm_rejected']} Claude proposals rejected and replaced).")
    print("Seeding, fitness, selection and termination were code in both runs.")
    for name, r, secs in (("claude", llm, llm_secs), ("grid", grid, grid_secs)):
        print(f"{name:7s} fitness {r.best_score:.3f}  held-out F1 {heldout_f1(r.best):.3f}  "
              f"{len(r.evaluated)} agents  {secs:.0f}s")
        print("        ", r.best.describe())
