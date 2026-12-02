"""
Experiment 13: Shift Reduce Parser for a given language
-------------------------------------------------------
Grammar of the language (you can change the GRAMMAR list below):
    E -> E + E
    E -> E - E
    E -> E * E
    E -> E / E
    E -> ( E )
    E -> id

Working of the parser (stack + input buffer):
    SHIFT  : move the next input symbol onto the stack
    REDUCE : if the top of the stack matches the right side of a rule
             (a "handle"), replace it with the left side
    ACCEPT : stack = $E and input = $
    ERROR  : nothing can be shifted or reduced

Because the grammar is ambiguous, a shift/reduce conflict can happen
(e.g. stack $E+E and next input *). It is solved with operator precedence:
if the next input operator has HIGHER precedence than the operator in the
handle, the parser SHIFTS; otherwise it REDUCES (just like yacc does).

Any identifier or number in the input is treated as "id".

HOW TO RUN:
    python exp13_shift_reduce_parser.py

SAMPLE INPUT:
    id + id * id

SAMPLE OUTPUT:
    Stack                Input Buffer         Action
    -------------------- -------------------- --------------------
    $                    id+id*id$            Shift id
    $id                  +id*id$              Reduce E -> id
    $E                   +id*id$              Shift +
    $E+                  id*id$               Shift id
    $E+id                *id$                 Reduce E -> id
    $E+E                 *id$                 Shift *
    $E+E*                id$                  Shift id
    $E+E*id              $                    Reduce E -> id
    $E+E*E               $                    Reduce E -> E*E
    $E+E                 $                    Reduce E -> E+E
    $E                   $                    Accept

    Result: String ACCEPTED

ANOTHER INPUT:  id + * id
    ...
    $E+*                 id$                  Shift id
    $E+*id               $                    Reduce E -> id
    $E+*E                $                    Error
    Result: String REJECTED
"""

import re

START = "E"
GRAMMAR = [
    ("E", ["E", "+", "E"]),
    ("E", ["E", "-", "E"]),
    ("E", ["E", "*", "E"]),
    ("E", ["E", "/", "E"]),
    ("E", ["(", "E", ")"]),
    ("E", ["id"]),
]
PRECEDENCE = {"+": 1, "-": 1, "*": 2, "/": 2}


def tokenize(text):
    toks = []
    for word, ch in re.findall(r"([A-Za-z_]\w*|\d+(?:\.\d+)?)|(\S)", text):
        toks.append("id" if word else ch)
    return toks + ["$"]


def find_handle(stack, lookahead):
    """Return (lhs, rhs) of the rule to reduce, or None to shift."""
    # try the longest right-hand side first
    for lhs, rhs in sorted(GRAMMAR, key=lambda r: -len(r[1])):
        k = len(rhs)
        if len(stack) - 1 >= k and stack[-k:] == rhs:
            # precedence check for "E op E" handles
            ops = [s for s in rhs if s in PRECEDENCE]
            if ops and lookahead in PRECEDENCE and \
                    PRECEDENCE[lookahead] > PRECEDENCE[ops[0]]:
                return None             # shift instead (higher precedence ahead)
            return lhs, rhs
    return None


def parse(tokens):
    stack, i = ["$"], 0
    print(f"\n{'Stack':<20} {'Input Buffer':<20} Action")
    print(f"{'-'*20} {'-'*20} {'-'*20}")
    while True:
        st = "".join(stack)
        inp = "".join(tokens[i:])
        look = tokens[i]

        if stack == ["$", START] and look == "$":
            print(f"{st:<20} {inp:<20} Accept")
            return True

        rule = find_handle(stack, look)
        if rule:
            lhs, rhs = rule
            print(f"{st:<20} {inp:<20} Reduce {lhs} -> {''.join(rhs)}")
            del stack[-len(rhs):]
            stack.append(lhs)
        elif look != "$":
            print(f"{st:<20} {inp:<20} Shift {look}")
            stack.append(look)
            i += 1
        else:
            print(f"{st:<20} {inp:<20} Error")
            return False


def main():
    print("Grammar:")
    for lhs, rhs in GRAMMAR:
        print(f"  {lhs} -> {' '.join(rhs)}")
    text = input("\nEnter the input string (e.g. id + id * id): ")
    ok = parse(tokenize(text))
    print("\nResult: String", "ACCEPTED" if ok else "REJECTED")


if __name__ == "__main__":
    main()
