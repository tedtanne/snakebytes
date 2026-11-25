# SnakeByte[17] The Metropolis Algorithm

Published 2024-10-03 · [read the post](https://www.tedtanner.org/snakebyte17-the-metropolis-algorithm/)

## Run it

```bash
pip install numpy matplotlib pymc
cd 17-metropolis
python metropolis_numpy.py
python metropolis_pymc.py
```

## Changes from the published code

- Both run as published.
- The PyMC version as written draws 10,000 samples of a 10,000-dimensional variable on 5 chains, which is several gigabytes of draws. `run_all.py` runs a smaller smoke version (300 draws, 2 chains) by substitution; the file itself is unchanged.

The code exactly as it appeared in the post is in [`published.md`](published.md).
