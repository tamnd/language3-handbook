"""A square of letters with hidden words. The same words give the same square."""

import functools
import random

from .script import clusters

WAYS = ((0, 1, "right"), (1, 0, "down"), (1, 1, "diagonal"))


def letters(word):
    """The letters of a word with their marks, large and without spaces. In Hindi and Khmer a letter is a whole written sign."""
    return [c.upper() if len(c.upper()) == 1 else c for c in clusters(word) if c[0].isalpha()]


def square(words):
    """The rows of the square, and for each word its row, its column and its way, counted from 1."""
    return _square(tuple(words))


@functools.cache
def _square(words):
    found = [letters(w) for w in words]
    if short := [w for w, x in zip(words, found) if len(x) < 2]:
        raise ValueError(f"a word to hide has two or more written signs, and these have one: {', '.join(short)}")
    size = max(6, max(map(len, found)) + 1, int(sum(map(len, found)) ** 0.5 * 1.35) + 1)
    for seed in range(4000):
        rng = random.Random(seed)
        grid, places = [[""] * size for _ in range(size)], {}
        for i in sorted(range(len(found)), key=lambda i: -len(found[i])):
            word, options = found[i], []
            for dy, dx, way in WAYS:
                for y in range(size - dy * (len(word) - 1)):
                    for x in range(size - dx * (len(word) - 1)):
                        a, b = y, x
                        for c in word:
                            if grid[a][b] not in ("", c):
                                break
                            a, b = a + dy, b + dx
                        else:
                            options.append((y, x, dy, dx, way))
            if not options:
                break
            y, x, dy, dx, way = rng.choice(options)
            for k, c in enumerate(word):
                grid[y + dy * k][x + dx * k] = c
            places[i] = (y + 1, x + 1, way)
        if len(places) < len(found):
            continue
        pool = sorted({c for w in found for c in w})
        grid = [[c or rng.choice(pool) for c in row] for row in grid]
        if all(count(grid, w) == 1 for w in found):
            return grid, [places[i] for i in range(len(found))]
    raise ValueError(f"no square for the words {list(words)}")


def count(grid, word):
    size, far, n = len(grid), len(word) - 1, 0
    for y, row in enumerate(grid):
        for x, first in enumerate(row):
            if first != word[0]:
                continue
            for dy, dx in ((-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)):
                if 0 <= y + dy * far < size and 0 <= x + dx * far < size:
                    a, b = y, x
                    for c in word:
                        if grid[a][b] != c:
                            break
                        a, b = a + dy, b + dx
                    else:
                        n += 1
    return n // 2 if len(word) > 1 and word == word[::-1] else n
