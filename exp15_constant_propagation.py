"""
Experiment 15: Constant Propagation (with constant folding)
-----------------------------------------------------------
If a variable is assigned a constant (x = 5), every later use of x can be
replaced by 5 until x is assigned again. After replacing, an expression
whose operands are all constants is computed at compile time (folding),
and the result itself becomes a new constant that can be propagated.

Input: three-address statements, one per line, in the form
        variable = operand
        variable = operand  op  operand        (op: + - * / %)
       (operand = variable name or number). Finish with a line: END

HOW TO RUN:
    python exp15_constant_propagation.py

SAMPLE INPUT:
    a = 10
    b = a + 5
    c = b * 2
    d = c - x
    a = y
    e = a + b
    f = e / 2
    g = 3 * 4
    END

SAMPLE OUTPUT:
    No  Original statement    Optimized statement   Constants known after this line
    --  --------------------  --------------------  -------------------------------
    1   a = 10                a = 10                a=10
    2   b = a + 5             b = 15                a=10, b=15
    3   c = b * 2             c = 30                a=10, b=15, c=30
    4   d = c - x             d = 30 - x            a=10, b=15, c=30
    5   a = y                 a = y                 b=15, c=30
    6   e = a + b             e = a + 15            b=15, c=30
    7   f = e / 2             f = e / 2             b=15, c=30
    8   g = 3 * 4             g = 12                b=15, c=30, g=12

    Optimized code:
    a = 10
    b = 15
    c = 30
    d = 30 - x
    a = y
    e = a + 15
    f = e / 2
    g = 12
"""

import re

NUM_RE = re.compile(r"^-?\d+(\.\d+)?$")


def is_num(s):
    return bool(NUM_RE.match(s))


def to_num(s):
    v = float(s)
    return int(v) if v.is_integer() else v


def fold(a, op, b):
    x, y = to_num(a), to_num(b)
    if op == "+": r = x + y
    elif op == "-": r = x - y
    elif op == "*": r = x * y
    elif op == "/":
        if y == 0:
            return None
        r = x / y
    elif op == "%":
        if y == 0:
            return None
        r = x % y
    else:
        return None
    return str(int(r)) if float(r).is_integer() else str(round(r, 6))


def main():
    print("Enter three-address statements (type END to finish):")
    stmts = []
    while True:
        try:
            line = input().strip()
        except EOFError:
            break
        if line.upper() == "END":
            break
        if line:
            stmts.append(line.rstrip(";"))

    consts = {}          # variable -> constant value (as string)
    optimized = []
    print(f"\n{'No':<3} {'Original statement':<21} {'Optimized statement':<21} "
          "Constants known after this line")
    print(f"{'--':<3} {'-'*20:<21} {'-'*20:<21} {'-'*31}")

    for no, st in enumerate(stmts, 1):
        lhs, rhs = [p.strip() for p in st.split("=", 1)]
        parts = rhs.split()
        # step 1: propagate - replace known variables by constants
        parts = [consts.get(p, p) for p in parts]

        # step 2: fold if every operand is a constant
        new_rhs = " ".join(parts)
        if len(parts) == 3 and is_num(parts[0]) and is_num(parts[2]):
            r = fold(parts[0], parts[1], parts[2])
            if r is not None:
                new_rhs = r

        # step 3: update the constant table
        if is_num(new_rhs):
            consts[lhs] = new_rhs
        else:
            consts.pop(lhs, None)      # lhs is no longer a constant

        new_st = f"{lhs} = {new_rhs}"
        optimized.append(new_st)
        table = ", ".join(f"{k}={v}" for k, v in sorted(consts.items())) or "-"
        print(f"{no:<3} {st:<21} {new_st:<21} {table}")

    print("\nOptimized code:")
    for s in optimized:
        print(s)


if __name__ == "__main__":
    main()
