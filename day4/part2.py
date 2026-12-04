from pathlib import Path


def shortest_period(barcode):
    n = len(barcode)
    for p in range(1, n + 1):
        # With p instructions, position i is printed by instruction i % p,
        # so all known colors in the same group must be the same color.
        ok = True
        for start in range(p):
            known = set(barcode[start::p])
            known.discard("?")
            if len(known) > 1:
                ok = False
                break
        if ok:
            return p
    return n


def solve(text):
    # The whole document is one barcode: join every line together.
    barcode = "".join(text.split())
    return shortest_period(barcode)


if __name__ == "__main__":
    input_path = Path(__file__).parent / "input.txt"
    print("Answer:", solve(input_path.read_text()))
