# Snake_Byte[3]: Getting Strung Out
# Outputs from the post are shown as comments.

a = " "  # with either single or double quotes

a = 'i w"ish you water'        # single quotes can hold double quotes
A = "i w'ish you water"        # double quotes can hold single quotes
A = """... i wish you water """  # triple quotes
print(a, A, sep="\n")

s = 't\nc\nt\njr'
print(s)
# t
# c
# t
# jr

s = 'a\0b\0c'
print(s)
print(len(s))
# abc   (the nulls are there, just invisible)
# 5

a = "i wish"
print(len(a))
b = " you water"
print(len(b))
c = a + b
print(len(c))
print(c)
# 6
# 10
# 16
# i wish you water

S = "i wish you water"
print(S[0], S[4], S[-1])
# i s r

S = "i wish you water"
print(S[1:3], S[2:10], S[9:10])
#  w wish you u

S = "i wish you water"
try:
    S[0] = "x"
except TypeError as e:
    print("TypeError:", e)
# TypeError: 'str' object does not support item assignment

S = "i wish you water"
S = 'x ' + S[2] + S[3:17]
print(S)
# x wish you water

S = "i wish you water"
S = S.replace('i wish you water', 'x wish you water')
print(S)
# x wish you water

# capitalize the first letter in a string:
S = "i wish you water"
print(S.capitalize())
# 'I wish you water'

# capitalize all the letters in a string:
print(S.upper())
# 'I WISH YOU WATER'

# check if the string is a digit:
print(S.isdigit())
# False

# check it again:
S = "999"
print(S.isdigit())
# True

# strip trailing spaces in a string:
S = "i wish you water     "
x = S.rstrip()
print("of all fruits", x, "is my favorite")
# of all fruits i wish you water is my favorite
