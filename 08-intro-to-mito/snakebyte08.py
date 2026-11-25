# Snake_Bytes[8]: Intro To Mito
# Mito is a spreadsheet inside Jupyter that writes pandas code for every click.
# The UI itself needs a notebook:
#
#     import mitosheet
#     mitosheet.sheet()
#
# This file runs the three pieces of code Mito generated in the post, outside the
# notebook. register_analysis() only matters inside Mito, so it is left out.
from pathlib import Path

import pandas as pd


# Mito's generated code calls mitosheet.flatten_column_header. Importing mitosheet
# outside a notebook can stall for minutes, so this is the same helper inline:
def flatten_column_header(col):
    return "_".join(str(c) for c in col if str(c) != "").strip("_")

HERE = Path(__file__).parent
NBA = HERE / "nba.csv" if (HERE / "nba.csv").exists() else HERE / "nba_sample.csv"

# Imported nba.csv
nba = pd.read_csv(NBA)

# Pivoted into nba
tmp_df = nba[['Team', 'Position', 'Number']]
pivot_table = tmp_df.pivot_table(
    index=['Team'],
    columns=['Number'],
    values=['Position'],
    aggfunc={'Position': ['count']}
)
# pandas 2 removed set_axis(..., inplace=True); assign the result instead
pivot_table = pivot_table.set_axis([flatten_column_header(col) for col in pivot_table.keys()], axis=1)
nba_pivot = pivot_table.reset_index()
print(nba_pivot)

# Changed Salary to dtype datetime (Mito's literal suggestion; it is a silly
# thing to do to a salary, which is rather the point of looking at generated code)
nba2 = pd.read_csv(NBA)
nba2['Salary'] = pd.to_datetime(nba2['Salary'], unit='s', errors='coerce')
print(nba2[['Name', 'Salary']])

# Filtered Weight
nba3 = pd.read_csv(NBA)
nba3 = nba3[nba3['Weight'] < 180]
print(nba3)
