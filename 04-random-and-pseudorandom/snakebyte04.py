# Snake_Byte[4]: Random and PseudoRandom Numbers
# Your numbers will differ from the post: that is the point.
import random

import matplotlib.pyplot as plt

for i in range(5):
    x = random.random() * 100
    print(x)

mySurfBoardlist = ["longboard", "shortboard", "boogieboard"]
for z in range(5):
    print(random.choice(mySurfBoardlist))

for i in range(5):
    print(random.randrange(10, 100, 1))

# store the random numbers in a list
nums = []
mu = 100
sigma = 50

for i in range(100000):
    temp = random.gauss(mu, sigma)
    nums.append(temp)

# plot the distribution
plt.hist(nums, bins=500, ec="red")
plt.savefig("gauss_hist.png", dpi=120)
plt.show()
