import pdb


def faulty_function():
    return 1 / 0


try:
    faulty_function()
except ZeroDivisionError:
    pdb.post_mortem()  # they need to add a pre-mortem, what can go wrong will...
