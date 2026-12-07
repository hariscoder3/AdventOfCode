from fractions import Fraction
from pathlib import Path

from part1 import AT, BETWEEN, OFFSET


def equations(lines):
    """Turn every instruction into linear equations, one set per axis.

    Each equation is (coefficients, constant) meaning sum(coef * name) = constant.
    Unlike part 1, every line is kept: some names are described more than once,
    and some (like X) are only ever mentioned, never placed directly.
    """
    eq_x, eq_y = [], []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        if m := AT.match(line):
            name, x, y = m.groups()
            eq_x.append(({name: 1}, int(x)))
            eq_y.append(({name: 1}, int(y)))
        elif m := OFFSET.match(line):
            name, dx, dy, base = m.groups()
            eq_x.append(({name: 1, base: -1}, int(dx)))
            eq_y.append(({name: 1, base: -1}, int(dy)))
        elif m := BETWEEN.match(line):
            # name is halfway: 2*name - a - b = 0
            name, a, b = m.groups()
            for eqs in (eq_x, eq_y):
                coef = {name: 2}
                coef[a] = coef.get(a, 0) - 1
                coef[b] = coef.get(b, 0) - 1
                eqs.append((coef, 0))
        else:
            raise ValueError(f"can't read line: {line}")
    return eq_x, eq_y


def solve_axis(eqs):
    """Gauss-Jordan elimination; returns every name whose value is fixed."""
    pivots = {}  # pivot name -> (row, constant), row includes the pivot with coef 1
    for coef, const in eqs:
        row = {k: Fraction(v) for k, v in coef.items() if v}
        const = Fraction(const)
        # Remove names that are already pivots.
        while hit := next((k for k in row if k in pivots), None):
            factor = row[hit]
            prow, pconst = pivots[hit]
            for k, v in prow.items():
                row[k] = row.get(k, 0) - factor * v
                if row[k] == 0:
                    del row[k]
            const -= factor * pconst
        if not row:
            continue  # repeated or consistent extra information
        pivot = next(iter(row))
        scale = row[pivot]
        row = {k: v / scale for k, v in row.items()}
        const /= scale
        # Remove the new pivot from the existing rows.
        for k, (prow, pconst) in pivots.items():
            if pivot in prow:
                factor = prow[pivot]
                for kk, v in row.items():
                    prow[kk] = prow.get(kk, 0) - factor * v
                    if prow[kk] == 0:
                        del prow[kk]
                pivots[k] = (prow, pconst - factor * const)
        pivots[pivot] = (row, const)
    # A name is fixed when its row has no other unknowns left in it.
    return {k: c for k, (row, c) in pivots.items() if len(row) == 1}


def fmt(value):
    return str(value.numerator) if value.denominator == 1 else str(float(value))


def solve(lines, target="X"):
    eq_x, eq_y = equations(lines)
    xs, ys = solve_axis(eq_x), solve_axis(eq_y)
    return f"{fmt(xs[target])},{fmt(ys[target])}"


if __name__ == "__main__":
    input_path = Path(__file__).parent / "input.txt"
    print("Answer:", solve(input_path.read_text().splitlines()))
