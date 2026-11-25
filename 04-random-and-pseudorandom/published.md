# Code exactly as published

Snake_Byte[4]: Random and PseudoRandom Numbers (2021-11-10)
https://www.tedtanner.org/snake_byte4-random-and-pseudorandom-numbers/

Every code block from the post, in order, unedited. The runnable version lives next to this file.

## Block 1

```
%system
import random
for i in range (5):
    x = random.random() * 100
    print (x)
```

## Block 2

```
63.281889167063035
0.13679757425121286
47.697874648329
96.66882808709684
76.63300711554905
```

## Block 3

```
for z in range (5):
mySurfBoardlist = ["longboard", "shortboard", "boogieboard"]
print(random.choice(mySurfBoardlist))
```

## Block 4

```
longboard
boogieboard
boogieboard
longboard
shortboard
```

## Block 5

```
for i in range (5): 
      print(random.randrange(10, 100,1))
```

## Block 6

```
84
21
94
91
87
```

## Block 7

```
# import the required libraries 
import random 
import matplotlib.pyplot as plt 
#set the inline magic
%matplotlib inline   
# store the random numbers in a list 
nums = [] 
mu = 100
sigma = 50
    
for i in range(100000): 
    temp = random.gauss(mu, sigma) 
    nums.append(temp) 
        
# plot the distribution 
plt.hist(nums, bins = 500, ec="red") 
plt.show()
```

