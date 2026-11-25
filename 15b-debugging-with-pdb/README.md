# SnakeByte [15]: Debugging With pdb In The Trenches

Published 2024-05-22 · [read the post](https://www.tedtanner.org/snakebyte-15-debugging-with-pdb-in-the-trenches/)

## Run it

```bash
cd 15b-debugging-with-pdb
python example.py < session.txt
python post_mortem.py
```

## Changes from the published code

- Runs as published. `session.txt` holds the debugger commands from the post, so `python example.py < session.txt` replays the session without typing.
- One extra `n` at the start of `session.txt`: since Python 3.13, `pdb.set_trace()` stops on its own line rather than the next one, so you step once to reach `total = add(x, y)` where the post's session began.

The code exactly as it appeared in the post is in [`published.md`](published.md).
