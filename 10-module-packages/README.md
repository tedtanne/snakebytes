# Snake_Byte[10] - Module Packages

Published 2022-09-14 · [read the post](https://www.tedtanner.org/snake_byte10-module-packages/)

## Run it

```bash
cd 10-module-packages
python snakebyte10.py
```

## Changes from the published code

- The post shows import statements for packages that do not exist; `dir1/dir2/mod.py` and `pkg/` were added so they have something to import.
- The relative imports (`from . import spam`) only work inside a package, so they live in `pkg/eggs.py`.

The code exactly as it appeared in the post is in [`published.md`](published.md).
