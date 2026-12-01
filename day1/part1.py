from collections import Counter
from pathlib import Path


def solve(lines):
    ids = [int(line) for line in lines if line.strip()]
    counts = Counter(ids)
    top = counts.most_common(3)
    result = 1
    for id_, _ in top:
        result *= id_
    return top, result


if __name__ == "__main__":
    input_path = Path(__file__).parent / "input.txt"
    top, answer = solve(input_path.read_text().splitlines())
    print("Top 3 IDs (id, count):", top)
    print("Answer:", answer)
