# Snake_Byte[6]: Algorithm Complexity
# The post shows these as bare snippets; here each one is a function you can time.
import time


def nested_print(n, m):
    """O(n*m): every i meets every j."""
    k = 0
    for i in range(n):
        for j in range(m):
            k = k + 1          # the post printed i here; counting keeps the output sane
    return k


def any_zero(t):
    """O(n) worst case, O(1) best case: stop at the first zero."""
    n = len(t)
    for i in range(n):
        if t[i] == 0:
            return 0
    return 1


def count_pairs(n, m):
    """O(n*m) again."""
    res = 0
    for i in range(n):
        for j in range(m):
            res += 1
    return res


if __name__ == "__main__":
    for n in (100, 200, 400):
        t0 = time.perf_counter(); nested_print(n, n); dt = time.perf_counter() - t0
        print(f"n=m={n:4d}  O(n*m) loop took {dt * 1e3:6.2f} ms")
    print(any_zero([5, 0, 7]), any_zero([5, 6, 7]))
    print(count_pairs(3, 4))
