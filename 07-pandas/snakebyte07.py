# Snake_Byte[7]: Pandas (Not The Animal)
# The post reads nba.csv (the GeeksforGeeks NBA dataset). If you have it, put it
# next to this file. Otherwise this falls back to nba_sample.csv, a two-row
# stand-in rebuilt from the output printed in the post.
from pathlib import Path

# import pandas, pd is the industry shorthand
import pandas as pd

HERE = Path(__file__).parent
NBA = HERE / "nba.csv" if (HERE / "nba.csv").exists() else HERE / "nba_sample.csv"

# check the version
print(pd.__version__)

data = pd.Series([0.1, 0.2, 0.3, 0.4, 0.5])
print(data)
print(data.values)
print(data.index)
# RangeIndex(start=0, stop=5, step=1)

# Python code demonstrate creating
# DataFrame from dict narray / lists
# By default addresses.

# initialise data of lists.
data = {'Name': ['Bob', 'Carol', 'Alice', ''],
        'Age': [18, 20, 22, 24]}

# Create DataFrame
df = pd.DataFrame(data)

# Print the output.
print(df)

# making data frame from csv file
data = pd.read_csv(NBA, index_col="Name")

# retrieving row by loc method
first = data.loc["Avery Bradley"]
second = data.loc["R.J. Hunter"]

print(first, "\n\n\n", second)
