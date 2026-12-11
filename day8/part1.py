import re
from pathlib import Path


def parse(text):
    seed = re.search(r"Seed:\s*(\w+)", text).group(1)
    start = int(re.search(r"Password start:\s*(\d+)", text).group(1))
    length = int(re.search(r"Password length:\s*(\d+)", text).group(1))
    return seed, start, length


def extend(seed, needed):
    s = seed
    n = 1
    while len(s) < needed:
        # Step n: take n letters starting at the nth letter, append them reversed.
        s += s[n - 1:2 * n - 1][::-1]
        n += 1
    return s


def solve(text):
    seed, start, length = parse(text)
    s = extend(seed, start + length - 1)
    return s[start - 1:start - 1 + length]


if __name__ == "__main__":
    input_path = Path(__file__).parent / "input.txt"
    print("Answer:", solve(input_path.read_text()))
