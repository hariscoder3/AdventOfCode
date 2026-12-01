from collections import Counter
from pathlib import Path


def solve(lines):
    ids = [int(line) for line in lines if line.strip()]
    counts = Counter(ids)
    bottom = sorted(counts.items(), key=lambda item: item[1])[:3]
    result = 1
    for id_, _ in bottom:
        result *= id_
    return bottom, result


if __name__ == "__main__":
    input_path = Path(__file__).parent / "input.txt"
    bottom, answer = solve(input_path.read_text().splitlines())
    print("Least common 3 IDs (id, count):", bottom)
    print("Answer:", answer)
