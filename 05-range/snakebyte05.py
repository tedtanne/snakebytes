# Snake_Byte[5]: Range
import matplotlib.pyplot as plt

# lets see how this works (in Python 3 range is lazy; list() shows the values):
print(list(range(4)))
# [0, 1, 2, 3]

# Start with 1 for initial index
print(list(range(1, 4)))
# [1, 2, 3]

x_cords = range(-50, 50)
y_cords = [x * x for x in x_cords]

plt.plot(x_cords, y_cords)
plt.savefig("parabola.png", dpi=120)
plt.show()

for i in range(3):
    print(i, "Pythons")
# 0 Pythons
# 1 Pythons
# 2 Pythons

L = [1, 2, 3, 4, 5, 6]
# now add one to each row
# or L[i] = L[i] + 1 used all
# the time in matrix operations
for i in range(len(L)):
    L[i] += 1
print(L)
# [2, 3, 4, 5, 6, 7]
