# Snake_Byte[7]: Pandas (Not The Animal)

Published 2022-08-17 · [read the post](https://www.tedtanner.org/snake_byte7-pandas-not-the-animal/)

## Run it

```bash
pip install pandas
cd 07-pandas
python snakebyte07.py
```

## Changes from the published code

- `nba.csv` (the GeeksforGeeks NBA dataset) is not redistributed here. Drop it next to the script and it will be used; otherwise the script falls back to `nba_sample.csv`, the two rows printed in the post.
- The last block in the post (`with pd.read_csv(file_path, **csv_reader_params) ...`) is a fragment of production FHIR conversion code. It is kept in `published.md` but cannot run on its own.

The code exactly as it appeared in the post is in [`published.md`](published.md).
