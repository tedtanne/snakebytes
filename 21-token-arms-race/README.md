# SnakeByte[21]: The Token Arms Race: Architectures Behind Long-Context Foundation Models

Published 2025-07-09 · [read the post](https://www.tedtanner.org/snakebyte21-the-token-arms-race-architectures-behind-long-context-foundation-models/)

## Run it

```bash
pip install torch numpy
cd 21-token-arms-race
python rope.py
python sparse_attention.py
python sparse_attention_fixed.py
python moe.py
python sliding_window_recurrence.py
```

## Changes from the published code

- All four run as published. Outputs differ from the post because the inputs are random.
- Bug found: the sliding-window mask in `sparse_attention.py`, `torch.triu(ones, diagonal=1-window_size)`, masks the current token, the recent past and the future, and keeps only the distant past. The first rows have nothing left to attend to, so the output contains NaN; the shape print in the post hid it. The published file now also prints whether there are NaNs (there are), and `sparse_attention_fixed.py` uses a causal sliding window: the current token plus the `window_size - 1` before it.

The code exactly as it appeared in the post is in [`published.md`](published.md).
