# Snake_Byte[2]: Comparisons and Equality
# Outputs from the post are shown as comments.

# same value with unique objects
A1 = [2, ('b', 3)]
A2 = [2, ('b', 3)]

# Are they equivalent?  Same Objects?
print(A1 == A2, A1 is A2)
# (True, False)

StringThing1 = "water"
StringThing2 = "water"
print(StringThing1 == StringThing2, StringThing1 is StringThing2)
# (True, True)

# In the post's Jupyter session this printed (True, False). Whether two equal
# strings are the same object is an interpreter detail (interning): in a
# script, the compiler may share one constant and print (True, True).
StringThing1 = "i wish you water"
StringThing2 = "".join(["i wish ", "you water"])   # built at runtime: a distinct object
print(StringThing1 == StringThing2, StringThing1 is StringThing2)
# (True, False)

is_nice = True
state = "nice" if is_nice else "ain't nice"
print(state)

# chained comparisons: these two lines mean the same thing
a, b, c, d = 1, 2, 2, 3
print(a < b <= c < d)
print(a < b and b <= c and c < d)

MyList = [None] * 50
print(MyList)
