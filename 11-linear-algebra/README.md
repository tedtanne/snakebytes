# Snake_Byte[11] Linear Algebra, Matrices and Products - Oh My!

Published 2022-10-19 · [read the post](https://www.tedtanner.org/snake_byte11-linear-algebra-matrices-and-products-oh-my/)

## Run it

```bash
pip install numpy sympy
cd 11-linear-algebra
python snakebyte11.py
```

## Changes from the published code

- The first block uses `x`, `y`, `x1`... before defining them; they are now sympy symbols.
- `np.matrix('0 1:2 3')` fails; numpy separates rows with `;`.
- Stray leading spaces removed from the last block (an IndentationError as published).

The code exactly as it appeared in the post is in [`published.md`](published.md).
