# Code exactly as published

Snake_Byte[5]: Range (2021-11-17)
https://www.tedtanner.org/snake_byte5-range/

Every code block from the post, in order, unedited. The runnable version lives next to this file.

## Block 1

```
# lets see how this works:
range(4)
[0,1,2,3]
```

## Block 2

```
# Start with 1 for intial index
range (1,4)
[1,2,3]
```

## Block 3

```
%matplotlib inline
x_cords = range(-50,50)
y_cords = [x*x for x in x_cords]

plt.plot(x_cords, y_cords)
plt.show()
```

## Block 4

```
for i in range (3):
    print(i,"Pythons")
```

## Block 5

```
0 Pythons
1 Pythons 
2 Pythons
```

## Block 6

```
L = [1,2,3,4,5,6]
#no add one to each row 
# or L[1] = L[i] +1 used all 
# the time in matrix operations
for i in range(len(L)): 
    L[i] += 1
print (L)
```

## Block 7

```
[2,3,4,5,6,7]
```

