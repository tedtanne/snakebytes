# Code exactly as published

Snake_Byte[7]: Pandas (Not The Animal) (2022-08-17)
https://www.tedtanner.org/snake_byte7-pandas-not-the-animal/

Every code block from the post, in order, unedited. The runnable version lives next to this file.

## Block 1

```
pip install pandas
```

## Block 2

```
#import pandas pd is the industry shorthand
import pandas as pd
#check the version
pd.__version__
```

## Block 3

```
[2]: '1.4.3'
```

## Block 4

```
data = pd.Series([0.1,0.2,0.3,0.4, 0.5])
data
```

## Block 5

```
[5]: 0    0.1
     1    0.2
     2    0.3
     3    0.4
     4    0.5
     dtype: float64
```

## Block 6

```
[6]: data.values
[6]: array([0.1, 0.2, 0.3, 0.4, 0.5])
```

## Block 7

```
[7]: data.index
[7]: RangeIndex(start=0, stop=5, step=1)
```

## Block 8

```
# Python code demonstrate creating 
# DataFrame from dict narray / lists 
# By default addresses.
 
import pandas as pd
 
# intialise data of lists.
data = {'Name':['Bob', 'Carol', 'Alice', ''],
        'Age':[18, 20, 22, 24]}
 
# Create DataFrame
df = pd.DataFrame(data)
 
# Print the output.
print(df)
```

## Block 9

```
 [8]:
    Name  Age
0    Bob   18
1  Carol   20
2  Alice   22
3          24
```

## Block 10

```
# importing pandas package
import pandas as pd
 
# making data frame from csv file
data = pd.read_csv("nba.csv", index_col ="Name")
 
# retrieving row by loc method
first = data.loc["Avery Bradley"]
second = data.loc["R.J. Hunter"]
 
 
print(first, "\n\n\n", second)
```

## Block 11

```
[9]:
Team        Boston Celtics
Number                 0.0
Position                PG
Age                   25.0
Height                 6-2
Weight               180.0
College              Texas
Salary           7730337.0
Name: Avery Bradley, dtype: object 

Team        Boston Celtics
Number                28.0
Position                SG
Age                   22.0
Height                 6-5
Weight               185.0
College      Georgia State
Salary           1148640.0
Name: R.J. Hunter, dtype: object
```

## Block 12

```
with pd.read_csv(file_path, **csv_reader_params) as buffer:
        for chunk in buffer:

            chunk: DataFrame = execute(chunk_tasks, chunk)

            # increment the source row number for the next chunk/buffer processed
            # add_row_num is the first task in the list
            starting_row_num = chunk["rowNum"].max() + 1
            chunk_tasks[0] = Task(name="add_row_num", params={"starting_index": starting_row_num})

            chunk: Series = chunk.apply(_convert_row_to_fhir, axis=1)

            for processing_exception, group_by_key, fhir_resources in chunk:
                yield processing_exception, group_by_key, fhir_resources
```

