# Snake_Byte[11]: Linear Algebra, Matrices and Products - Oh My!
from math import exp

import numpy as np
from sympy import symbols

# the post's first block uses variables before defining them; sympy symbols
# make them real variables, which is what the post meant
x, y, x1, x2, x3 = symbols("x y x1 x2 x3")

v1 = [x, y]          # list of variables
v2 = (-1, 2)         # tuple of numbers
v3 = (x1, x2, x3)    # tuple of variables

v4 = [exp(-i * 0.1) for i in range(150)]  # ye ole range loop
print(v1, v2, v3, len(v4))

# numpy's matrix string separates rows with ';' (the post had ':')
a = np.matrix('0 1; 2 3')
print(a)
# [[0 1]
#  [2 3]]

# dot product of two vectors: scalars first
a = 5
b = 7
print(np.dot(a, b))
# 35

# For 2-D arrays it is the matrix product
a = [[2, 1], [0, 3]]
b = [[1, 1], [3, 2]]
print(np.dot(a, b))
# [[5 4]
#  [9 6]]

# an inner product with transposition
x = np.array([[1], [0], [-1]])
y = np.array([[3], [2], [0]])
z = np.dot(np.transpose(x), y)
print(z)
# [[3]]
