# Code exactly as published

Snake_Byte:[13] The Describe Function. (2023-03-15)
https://www.tedtanner.org/snake_byte13-the-describe-function/

Every code block from the post, in order, unedited. The runnable version lives next to this file.

## Block 1

```
from sklearn.datasets import load_breast_cancer
import pandas as pd

#Load the breast cancer dataset
data = load_breast_cancer()
```

## Block 2

```
#Convert the data to a pandas dataframe
df = pd.DataFrame(data.data, columns=data.feature_names)
df['target'] = pd.Series(data.target)
```

## Block 3

```
#Use the describe() method to get a summary of the dataset
print(df.describe())
```

## Block 4

```
mean radius  mean texture  ...  worst symmetry      target
count   569.000000    569.000000  ...      569.000000  569.000000
mean     14.127292     19.289649  ...        0.290076    0.627417
std       3.524049      4.301036  ...        0.061867    0.483918
min       6.981000      9.710000  ...        0.156500    0.000000
25%      11.700000     16.170000  ...        0.250400    0.000000
50%      13.370000     18.840000  ...        0.282200    1.000000
75%      15.780000     21.800000  ...        0.317900    1.000000
max      28.110000     39.280000  ...        0.663800    1.000000

[8 rows x 31 columns]
```

