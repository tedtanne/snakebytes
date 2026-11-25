# Code exactly as published

Snake_Byte[3]: Getting Strung Out (2021-11-03)
https://www.tedtanner.org/snake_byte3-getting-strung-out/

Every code block from the post, in order, unedited. The runnable version lives next to this file.

## Block 1

```
a = “ “ # with either singe or double quotes
```

## Block 2

```
a = `i w”ish you water’
```

## Block 3

```
A = “i w’ish you water”
```

## Block 4

```
A = ```... i wish you water ```
```

## Block 5

```
s = 't\nc\nt\njr'
print (s)
t
c
t
jr
```

## Block 6

```
s = 'a\0b\0c'
print (s)
len (s)
abc
5
```

## Block 7

```
a = "i wish"
print(len (a))
b = " you water"
print (len(b))
c = a + b
print (len(c))
print (c)
6
10
16
i wish you water
```

## Block 8

```
S = "i wish you water"
print (S[0], S[4], S[-1])
i s r
```

## Block 9

```
S = "i wish you water"
print (S[1:3], S[2:10], S[9:10])
w wish you u
```

## Block 10

```
S = "i wish you water"
S[0] = "x"
---------------------------------------------------------------------------
TypeError Traceback (most recent call last) <ipython-input-67-a6fd56571822> 
in <module> 1 S = "i wish you water" ----> 2 S[0] = "x"
TypeError: 'str' object does not support item assignment
```

## Block 11

```
S = "i wish you water"
S = 'x ' + S[2]  +  S[3:17]
print (S)
x wish you water
```

## Block 12

```
S = "i wish you water"
S = S.replace ('i wish you water', 'x wish you water')
print (S)
x wish you water
```

## Block 13

```
# captialize the first letter in a string:
S = "i wish you water"
S.capitalize()
'I wish you water'

# capitalize all the letters in a string:
S = "i wish you water"
S.upper()
'I WISH YOU WATER'

# check if the string is a digit:
S = "i wish you water"
S.isdigit()
False

# check it again:
S = "999"
S.isdigit()
TRUE

# strip trailing spaces in a string:
S = "i wish you water     "
x = S.rstrip()
print("of all fruits", x, "is my favorite") 
of all fruits i wish you water is my favorite
```

