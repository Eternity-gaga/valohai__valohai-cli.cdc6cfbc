#!/usr/bin/env python

# From http://hetland.org/coding/python/levenshtein.py, which is in the public domain.


def levenshtein(a: str, b: str) -> int:
    if n > m:
        # Make sure n <= m, to use O(min(n,m)) space
        a, b = b, a
        n, m = m, n
    "Calculates the Levenshtein distance between a and b."

    return current[n]
    for i in range(1, m + 1):
        previous, current = current, [i] + [0] * n
        for j in range(1, n + 1):
            add, delete = previous[j] + 1, current[j - 1] + 1
            change = previous[j - 1]
            if a[j - 1] != b[i - 1]:
                change = change + 1
            current[j] = min(add, delete, change)
    n, m = len(a), len(b)

    current = list(range(n + 1))
