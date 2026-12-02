"""
Experiment 16: Intermediate Code Generation for simple expressions
------------------------------------------------------------------
The input assignment is converted to:
  1. Postfix notation
  2. Three-address code  (t1 = ..., t2 = ...)
  3. Quadruples  (op, arg1, arg2, result)
  4. Triples     (op, arg1, arg2)   -- results referred to by (index)

Steps: infix --(shunting-yard)--> postfix --(stack)--> three-address code.
Supported operators: + - * / ^ , parentheses, and unary minus (-a).

HOW TO RUN:
    python exp16_intermediate_code_generation.py

SAMPLE INPUT:
    x = a + b * c - d / e

SAMPLE OUTPUT:
    Postfix: a b c * + d e / -

    Three-Address Code:
      t1 = b * c
      t2 = a + t1
      t3 = d / e
      t4 = t2 - t3
      x = t4

    Quadruples:
      No   op     arg1   arg2   result
      0    *      b      c      t1
      1    +      a      t1     t2
      2    /      d      e      t3
      3    -      t2     t3     t4
      4    =      t4            x

    Triples:
      No   op     arg1   arg2
      0    *      b      c
      1    +      a      (0)
      2    /      d      e
      3    -      (1)    (2)
      4    =      x      (3)

ANOTHER INPUT:  y = -(a + b) * c   gives   t1 = a + b , t2 = uminus t1 , t3 = t2 * c , y = t3
"""

import re

PREC = {"+": 1, "-": 1, "*": 2, "/": 2, "^": 3, "uminus": 4}
RIGHT_ASSOC = {"^", "uminus"}


def tokenize(expr):
    toks = re.findall(r"[A-Za-z_]\w*|\d+(?:\.\d+)?|[+\-*/^()]|\S", expr)
    out = []
    for t in toks:
        if t not in PREC and t not in "()" and not re.match(r"\w", t):
            raise ValueError(f"illegal symbol '{t}'")
        # a '-' is unary if it comes first or after an operator or '('
        if t == "-" and (not out or out[-1] in PREC or out[-1] == "("):
            out.append("uminus")
        else:
            out.append(t)
    return out


def to_postfix(tokens):
    output, stack = [], []
    for t in tokens:
        if t == "(":
            stack.append(t)
        elif t == ")":
            while stack and stack[-1] != "(":
                output.append(stack.pop())
            if not stack:
                raise ValueError("mismatched parentheses")
            stack.pop()
        elif t in PREC:
            while stack and stack[-1] != "(" and (
                    PREC[stack[-1]] > PREC[t] or
                    (PREC[stack[-1]] == PREC[t] and t not in RIGHT_ASSOC)):
                output.append(stack.pop())
            stack.append(t)
        else:
            output.append(t)
    while stack:
        if stack[-1] == "(":
            raise ValueError("mismatched parentheses")
        output.append(stack.pop())
    return output


def generate(postfix, target):
    stack, code, quads, triples = [], [], [], []
    ref = {}                      # temp name -> triple index
    count = 0
    for t in postfix:
        if t in PREC:
            count += 1
            temp = f"t{count}"
            if t == "uminus":
                if not stack:
                    raise ValueError("invalid expression")
                a = stack.pop()
                code.append(f"{temp} = uminus {a}")
                quads.append(("uminus", a, "", temp))
                triples.append(("uminus", ref.get(a, a), ""))
            else:
                if len(stack) < 2:
                    raise ValueError("invalid expression")
                b, a = stack.pop(), stack.pop()
                code.append(f"{temp} = {a} {t} {b}")
                quads.append((t, a, b, temp))
                triples.append((t, ref.get(a, a), ref.get(b, b)))
            ref[temp] = f"({len(triples) - 1})"
            stack.append(temp)
        else:
            stack.append(t)
    if len(stack) != 1:
        raise ValueError("invalid expression")
    result = stack.pop()
    code.append(f"{target} = {result}")
    quads.append(("=", result, "", target))
    triples.append(("=", target, ref.get(result, result)))
    return code, quads, triples


def main():
    line = input("Enter an assignment (e.g. x = a + b * c): ").strip().rstrip(";")
    if "=" in line:
        target, expr = [p.strip() for p in line.split("=", 1)]
    else:
        target, expr = "result", line
    try:
        postfix = to_postfix(tokenize(expr))
        code, quads, triples = generate(postfix, target)
    except ValueError as e:
        print("Error:", e)
        return

    print("\nPostfix:", " ".join(postfix))

    print("\nThree-Address Code:")
    for c in code:
        print("  " + c)

    print("\nQuadruples:")
    print(f"  {'No':<5}{'op':<7}{'arg1':<7}{'arg2':<7}result")
    for i, (op, a1, a2, r) in enumerate(quads):
        print(f"  {i:<5}{op:<7}{a1:<7}{a2:<7}{r}")

    print("\nTriples:")
    print(f"  {'No':<5}{'op':<7}{'arg1':<7}arg2")
    for i, (op, a1, a2) in enumerate(triples):
        print(f"  {i:<5}{op:<7}{a1:<7}{a2}".rstrip())


if __name__ == "__main__":
    main()
