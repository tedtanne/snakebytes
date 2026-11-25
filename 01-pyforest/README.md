# Snake_Byte[1]_PyForest

Published 2021-02-26 · [read the post](https://www.tedtanner.org/snake_byte1_pyforest/)

## Run it

```bash
pip install pyforest
cd 01-pyforest
bash install.sh
python snakebyte01.py
```

## Changes from the published code

- The post's code is the three install commands; they are in `install.sh` unchanged.
- `snakebyte01.py` is new: a three-line smoke check that pyforest's lazy imports work.
- Heads up: `pip install pyforest` can fail on a fresh environment because its setup script imports `pkg_resources`, which recent setuptools no longer ships. `pip install --no-build-isolation pyforest` works when your environment's setuptools still has it.

The code exactly as it appeared in the post is in [`published.md`](published.md).
