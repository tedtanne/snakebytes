# Snake_Bytes[8] Intro_To_Mito

Published 2022-08-24 · [read the post](https://www.tedtanner.org/snake_bytes8-intro_to_mito/)

## Run it

```bash
pip install pandas
cd 08-intro-to-mito
python snakebyte08.py
```

## Changes from the published code

- The post's `import mitosheets; mito.sheet()` is misspelled; the working form is `import mitosheet; mitosheet.sheet()`, inside Jupyter.
- The three blocks of Mito-generated pandas code run here outside the notebook. `register_analysis()` only matters inside Mito and is left out.
- Mito's generated code used `set_axis(..., inplace=True)`, which pandas 2 removed; the result is now assigned.
- `flatten_column_header` is defined inline: importing `mitosheet` outside a notebook stalled for about five minutes in testing.
- Same `nba.csv` / `nba_sample.csv` arrangement as 07.

The code exactly as it appeared in the post is in [`published.md`](published.md).
