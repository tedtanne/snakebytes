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
