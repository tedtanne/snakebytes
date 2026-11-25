# Snake_Byte[12]: Dabl A High-Level Data Analysis Library in Python

Published 2023-02-08 · [read the post](https://www.tedtanner.org/snake_byte12-dabl-a-high-level-data-analysis-library-in-python/)

## Run it

```bash
pip install dabl scikit-learn pandas matplotlib
cd 12-dabl
python snakebyte12.py
```

## Changes from the published code

- dabl's last release (0.3.2) passes `multi_class=` to `LogisticRegression`, which scikit-learn 1.8 removed. A four-line shim drops the argument.
- Current `dabl.clean` leaves the `survived` labels as strings, which breaks scoring; they are cast to int.
- With those two fixes the final result matches the post exactly: best model `DecisionTreeClassifier(max_depth=1)`, accuracy 0.976.

The code exactly as it appeared in the post is in [`published.md`](published.md).
