# SnakeByte[24]: The Agent Generator (A Coat of Paint on a 2008 Patent)

A reverse engineering of US 8,412,646 B2 ("Systems and Methods for Automatic
Creation of Agent-Based Systems", Tanner Jr., Aldridge, Jorstad; granted 2013),
with a 2026 coat of paint.

    pip install numpy scikit-learn matplotlib pytest
    pytest -q test_claims.py      # one test per claim, ~10 s
    python benchmark.py 10 300,900  # four arms x ten seeds, ~10 min on 2 cores
    python make_figures.py        # figures + showcase.json

- agentgen.py     the patent: ontology, grid, transforms, learners, judges,
                  2008 generator, 2026 generator, islands, translation
- test_claims.py  claims 1-28, plus preconditions, islands, reproducibility
- benchmark.py    A/B/C/D arms: {2008, 2026} search x {1, 3} fitness recordings
- bench.json, showcase.json   the results quoted in the post

Figures from the published run: `sb24_bench.png`, `sb24_convergence.png`,
`sb24_detections.png`, `sb24_grid.png`.

## License and the patent

This folder is under the MIT License (see `LICENSE` here); the rest of the
repo is Apache 2.0. US 8,412,646 is owned by its assignee. This code is an
educational reimplementation of the published claims, and its license grants
no rights under that patent.
