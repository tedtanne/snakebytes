# Code exactly as published

Snake_Byte[2]: Comparisons and Equality (2021-10-27)
https://www.tedtanner.org/snake_byte2-comparisons-and-equality/

Every code block from the post, in order, unedited. The runnable version lives next to this file.

## Block 1

```
%system #command line majik in Jupyterlab
# same value with unique objects
A1 = [2, (‘b’, 3)] 
A2 = [2, (‘b’, 3)]

#Are they equivalent?  Same Objects?
A1 == A2, A1 is A2
(True, False)
```

## Block 2

```
StringThing1 = "water"
StringThing2 = "water"
StringThing1 == StringThing2, StringThing1 is StringThing2
(True, True)
```

## Block 3

```
StringThing1 = "i wish you water"
StringThing2 = "i wish you water"
StringThing1 == StringThing2,StringThing1 is StringThing2
(True, False)
```

## Block 4

```
is_nice = True
state = "nice" if is_nice else "ain’t nice"
print(state)
```

## Block 5

```
a < b <= c < d
```

## Block 6

```
a < b and b <= c and c < d
```

## Block 7

```
MyList = [None] * 50
Print (MyList)
[None, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None]
```

