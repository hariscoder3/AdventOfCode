from math import isqrt
from pathlib import Path

from part1 import parse

EXTRA = 100000000000000


def letter_at(seed, i):
    """Letter at 0-based position i of the (endlessly) extended string.

    The string is far too long to build, so instead we trace the position back:
    every letter added in step n is a copy of an earlier letter, so we keep
    jumping to that earlier position until we land inside the seed.
    """
    base = len(seed)
    while i >= base:
        # After step k the length is base + k(k+1)/2.
        # Find the step n whose added block contains position i.
        k = i - base
        n = (isqrt(8 * k + 1) - 1) // 2 + 1  # smallest n with n(n+1)/2 > k
        while base + n * (n - 1) // 2 > i:
            n -= 1
        while base + n * (n + 1) // 2 <= i:
            n += 1
        offset = i - (base + n * (n - 1) // 2)  # position inside the added block
        # Step n added s[n-1 : 2n-1] reversed, so block offset j copies s[2n-2-j].
        i = 2 * n - 2 - offset
    return seed[i]


def solve(text, extra=EXTRA):
    seed, start, length = parse(text)
    first = start + extra - 1  # 0-based
    return "".join(letter_at(seed, first + j) for j in range(length))


if __name__ == "__main__":
    input_path = Path(__file__).parent / "input.txt"
    print("Answer:", solve(input_path.read_text()))
