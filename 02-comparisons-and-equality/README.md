# Snake_Byte[2]: Comparisons and Equality

Published 2021-10-27 · [read the post](https://www.tedtanner.org/snake_byte2-comparisons-and-equality/)

## Run it

```bash
cd 02-comparisons-and-equality
python snakebyte02.py
```

## Changes from the published code

- Curly quotes from the blog editor replaced with straight ones; `Print` fixed to `print`; Jupyter `%system` magic removed.
- The bare `a < b <= c < d` lines get values so they run.
- The third example now builds the second string at runtime. Whether two equal string literals are the same object is an interning detail: in Jupyter the post saw `(True, False)`, but a script can print `(True, True)` for the same lines. A comment explains it.

The code exactly as it appeared in the post is in [`published.md`](published.md).
