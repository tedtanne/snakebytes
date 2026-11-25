# SnakeByte[20] Fractals Fractals Everywhere

Published 2025-04-23 · [read the post](https://www.tedtanner.org/snakebyte20-fractals-fractals-everywhere/)

## Run it

```bash
pip install numpy bokeh
cd 20-fractals
python mandelbrot.py
python mandelbrot_interactive.py
```

## Changes from the published code

- `output_notebook()` swapped for `output_file()` so the plots render outside Jupyter (each writes an HTML file).
- The step-by-step blocks in the post repeat the full interactive script, with one typo (`dh=initial_y_max - initial_y_max`, a zero-height image); the full script, which has it right, is the one kept.

The code exactly as it appeared in the post is in [`published.md`](published.md).
