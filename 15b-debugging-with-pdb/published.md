# Code exactly as published

SnakeByte [15]: Debugging With pdb In The Trenches (2024-05-22)
https://www.tedtanner.org/snakebyte-15-debugging-with-pdb-in-the-trenches/

Every code block from the post, in order, unedited. The runnable version lives next to this file.

## Block 1

```
# example.py  
import pdb  
  
def add(a, b):  
    result = a + b  
    return result  
  
def main():  
    x = 10  
    y = 20  
    pdb.set_trace()  # Breakpoint set here  
    total = add(x, y)  
    print(f'Total: {total}')  
  
if __name__ == '__main__':  
    main()
```

## Block 2

```
python example.py
```

## Block 3

```
> /path/to/example.py(11)main()  
-> total = add(x, y)  
(Pdb)
```

## Block 4

```
Pdb) 1
  6         def main():
  7             x = 10
  8             y = 20
  9             pdb.set_trace()  # Breakpoint here
 10  ->         total = add(x, y)
 11             print(f'Total: {total}')
 12     
 13         if __name__ == '__main__':
 14             main()
```

## Block 5

```
(Pdb) p x
10
(Pdb) p y
20
```

## Block 6

```
(Pdb) s
> /path/to/example.py(3)add()
-> result = a + b
(Pdb)
```

## Block 7

```
(Pdb) p a
10
(Pdb) p b
20
```

## Block 8

```
(Pdb) c
Total: 30
```

## Block 9

```
if x == 10:
    pdb.set_trace()
```

## Block 10

```
import pdb

def faulty_function():
    return 1 / 0

try:
    faulty_function()
except ZeroDivisionError:
    pdb.post_mortem() #they need to add a pre-mortem what can go wrong will...
```

## Block 11

```
python -m pdb example.py
```

