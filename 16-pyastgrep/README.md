# SnakeByte[16]: Enhancing Your Code Analysis with pyastgrep

Published 2024-05-29 · [read the post](https://www.tedtanner.org/snakebyte16-enhancing-your-code-analysis-with-pyastgrep/)

## Run it

```bash
pip install pyastgrep
cd 16-pyastgrep
bash queries.sh
python search_functions.py
```

## Changes from the published code

- pyastgrep queries are XPath over the AST. The post's `'FunctionDef'` silently matches nothing, and `'arg(arg=config)'` and `'Call(func=Name(id=print))'` are rejected as invalid. `queries.sh` has the working forms: `.//FunctionDef`, `.//arg[@arg="config"]`, `.//Call/func/Name[@id="print"]`.
- `search_functions.py` uses `.//FunctionDef` and takes a directory argument instead of the placeholder path.

The code exactly as it appeared in the post is in [`published.md`](published.md).
