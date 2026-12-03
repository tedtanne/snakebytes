# SnakeByte[24]: The Agent Generator (A Coat of Paint on a 2008 Patent)

A reverse engineering of US 8,412,646 B2 ("Systems and Methods for Automatic
Creation of Agent-Based Systems", Tanner Jr., Aldridge, Jorstad; granted 2013),
with a 2026 coat of paint.

    pip install -r requirements.txt
    python agentgen.py            # offline demo: 2008 vs 2026 search, translated agent, seconds
    pytest -q test_claims.py      # one test per claim, ~10 s
    python benchmark.py 10 300,900  # four arms x ten seeds, ~10 min on 2 cores
    python make_figures.py        # figures + showcase.json
    python llm_generate.py        # Claude as the mutation operator: NEEDS AN API KEY

Everything runs as is, offline, except `llm_generate.py`. That one calls
Claude (`claude-opus-5-5`) through the official Anthropic SDK: insert your
Anthropic API key where it says `INSERT_YOUR_ANTHROPIC_API_KEY_HERE` at the
top of the file, or export `ANTHROPIC_API_KEY`. Without a key it stops with a
message and makes no calls. A run is about 40 low-effort calls.

- agentgen.py     the patent: ontology, grid, transforms, learners, judges,
                  2008 generator, 2026 generator, islands, translation,
                  and Claude as a mutation operator (`claude_mutator`)
- test_claims.py  claims 1-28, plus preconditions, islands, reproducibility,
                  and the JSON shape Claude answers in
- benchmark.py    A/B/C/D arms: {2008, 2026} search x {1, 3} fitness recordings
- llm_generate.py the 2008 GP loop with Claude as a mutation operator for
                  about half the children (everything else is code), next
                  to the plain grid search on the same seed
- bench.json, showcase.json   the results quoted in the post

### What Claude does and does not do in `llm_generate.py`

Claude does **not** do the genetic programming. It is one mutation operator
inside the patent's GP loop (claim 1: evaluate, retain, add / remove / modify
transforms, repeat). The split, step by step:

| GP step | Who does it |
|---|---|
| Spec to allowed grid rows (ontology, spreading activation) | code |
| Seed the first population | code (`seed_agent`, random draws) |
| Fitness: train the learner, run the agent, score F1 | code (judge + scikit-learn) |
| Selection: rank, keep the elites, pick parents from the top half | code |
| **Variation: parent to child** | **coin flip per child: 50% Claude edits the parent's graph, 50% a random grid move** |
| Validity check | code (`valid()`); a bad, unchanged or refused Claude proposal is replaced by a random grid move |
| Termination, final selection | code |
| The comparison run printed afterwards | code only, no Claude |

There is no crossover anywhere; variation is mutation only, as in the
patent's loop. The `genetic` grid row is a small GA used as a *learner*
inside an agent; it is not the search, and Claude does not touch it. The
script prints how many children came from Claude and how many from grid
moves. `claude_mutator(rate=1.0)` would make Claude propose every child, but
selection, fitness and termination would still be code. The benchmark and
figures do not use Claude at all.

How it is wired: `generate(..., mutator=...)` takes any mutation operator.
`claude_mutator` asks Claude for a child using structured outputs (a JSON
schema whose rows are only the grid rows the ontology allowed) and shows it
the parent and the best agents scored so far.

Figures from the published run: `sb24_bench.png`, `sb24_convergence.png`,
`sb24_detections.png`, `sb24_grid.png`.

## License and the patent

This folder is under the MIT License (see `LICENSE` here); the rest of the
repo is Apache 2.0. US 8,412,646 is owned by its assignee. This code is an
educational reimplementation of the published claims, and its license grants
no rights under that patent.
