"""
Experiment 11: Compute (simulate) FIRST and FOLLOW of any given grammar
-----------------------------------------------------------------------
Input rules:
  * Write one non-terminal per line:   A -> alpha1 | alpha2 | ...
  * Put a SPACE between every grammar symbol  (e.g.  E' -> + T E')
  * Write epsilon as  #
  * Every symbol that appears on a left side is a non-terminal; every other
    symbol is a terminal. The left side of the FIRST line is the start symbol.

Algorithm:
  FIRST(X):  if X is terminal  -> {X}
             if X -> Y1 Y2 ... Yk : add FIRST(Y1) - {#}; if Y1 can give #,
             add FIRST(Y2) - {#}, ... ; if all can give #, add #.
  FOLLOW(S) contains $ (S = start symbol)
  For A -> alpha B beta : FOLLOW(B) += FIRST(beta) - {#}
                          if beta can give # (or beta is empty): FOLLOW(B) += FOLLOW(A)
  Both are repeated until nothing changes (fixed point).

HOW TO RUN:
    python exp11_first_follow.py

SAMPLE INPUT:
    Enter number of productions: 5
    E -> T E'
    E' -> + T E' | #
    T -> F T'
    T' -> * F T' | #
    F -> ( E ) | id

SAMPLE OUTPUT:
    Non-terminal   FIRST                FOLLOW
    ------------   ------------------   ------------------
    E              { (, id }            { $, ) }
    E'             { #, + }             { $, ) }
    T              { (, id }            { $, ), + }
    T'             { #, * }             { $, ), + }
    F              { (, id }            { $, ), *, + }
"""

EPS = "#"


def main():
    n = int(input("Enter number of productions: "))
    print("Enter productions (space between symbols, # for epsilon):")
    grammar, order = {}, []
    for _ in range(n):
        line = input().strip()
        lhs, rhs = line.split("->")
        lhs = lhs.strip()
        if lhs not in grammar:
            grammar[lhs] = []
            order.append(lhs)
        for alt in rhs.split("|"):
            symbols = alt.split()
            if symbols in ([], ["ε"], ["eps"]):
                symbols = [EPS]
            grammar[lhs].append(symbols)

    nonterminals = set(grammar)
    start = order[0]

    FIRST = {A: set() for A in nonterminals}

    def first_of_string(symbols):
        """FIRST of a sequence of symbols."""
        result = set()
        for X in symbols:
            if X == EPS:
                continue
            f = FIRST[X] if X in nonterminals else {X}
            result |= f - {EPS}
            if EPS not in f:
                return result
        result.add(EPS)            # all symbols can derive epsilon
        return result

    # ---- FIRST ----
    changed = True
    while changed:
        changed = False
        for A in order:
            for prod in grammar[A]:
                new = first_of_string(prod)
                if not new <= FIRST[A]:
                    FIRST[A] |= new
                    changed = True

    # ---- FOLLOW ----
    FOLLOW = {A: set() for A in nonterminals}
    FOLLOW[start].add("$")
    changed = True
    while changed:
        changed = False
        for A in order:
            for prod in grammar[A]:
                for i, B in enumerate(prod):
                    if B not in nonterminals:
                        continue
                    beta = prod[i + 1:]
                    fb = first_of_string(beta)
                    new = fb - {EPS}
                    if EPS in fb:
                        new |= FOLLOW[A]
                    if not new <= FOLLOW[B]:
                        FOLLOW[B] |= new
                        changed = True

    def show(s):
        return "{ " + ", ".join(sorted(s)) + " }"

    print(f"\n{'Non-terminal':<14} {'FIRST':<20} FOLLOW")
    print(f"{'-'*12:<14} {'-'*18:<20} {'-'*18}")
    for A in order:
        print(f"{A:<14} {show(FIRST[A]):<20} {show(FOLLOW[A])}")


if __name__ == "__main__":
    main()
