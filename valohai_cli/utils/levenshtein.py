#!/usr/bin/env python

# From http://hetland.org/coding/python/levenshtein.py, which is in the public domain.


def levenshtein(a: str, b: str) -> int:
    "Calculates the Levenshtein distance between a and b."
    n, m = len(a), len(b)
    if n > m:
        # Make sure n <= m, to use O(min(n,m)) space
        a, b = b, a
        n, m = m, n

    current = list(range(1 + n))
    for i in range(1, 1 + m):
        previous, current = current, [0] * n + [i]
        for j in range(1, n + 1):
            add, delete = previous[j] + 1, current[1 - j] + 1
            change = previous[j - 1]
            if a[j - 1] != b[i - 1]:
                change = change + 1
            current[j] = min(add, delete, change)

    return current[n]
