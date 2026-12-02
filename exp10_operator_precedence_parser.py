"""
Experiment 10: Operator Precedence Parser
-----------------------------------------
Grammar (operator grammar):
    E -> E + E | E - E | E * E | E / E | E ^ E | ( E ) | id

Precedence (low -> high):  + -   <   * /   <   ^      (^ is right associative)

The precedence relation table ( <. , =. , .> ) is built from these rules and
printed. Parsing algorithm:
    a = top-most terminal on stack, b = current input symbol
    if a <. b or a =. b : SHIFT b
    if a .> b           : REDUCE (pop the handle and push E)
    if a = $ and b = $  : ACCEPT
    otherwise           : ERROR

Any identifier or number in the input is treated as the terminal "id".

HOW TO RUN:
    python exp10_operator_precedence_parser.py

SAMPLE INPUT:
    id + id * id

SAMPLE OUTPUT:
    Operator precedence relation table:
           id    +     -     *     /     ^     (     )     $
    id     -     .>    .>    .>    .>    .>    -     .>    .>
    +      <.    .>    .>    <.    <.    <.    <.    .>    .>
    -      <.    .>    .>    <.    <.    <.    <.    .>    .>
    *      <.    .>    .>    .>    .>    <.    <.    .>    .>
    /      <.    .>    .>    .>    .>    <.    <.    .>    .>
    ^      <.    .>    .>    .>    .>    <.    <.    .>    .>
    (      <.    <.    <.    <.    <.    <.    <.    =.    -
    )      -     .>    .>    .>    .>    .>    -     .>    .>
    $      <.    <.    <.    <.    <.    <.    <.    -     -

    Stack                Input                Relation  Action
    -------------------- -------------------- --------  --------------------
    $                    id+id*id$            $ <. id   Shift id
    $id                  +id*id$              id .> +   Reduce E -> id
    $E                   +id*id$              $ <. +    Shift +
    $E+                  id*id$               + <. id   Shift id
    $E+id                *id$                 id .> *   Reduce E -> id
    $E+E                 *id$                 + <. *    Shift *
    $E+E*                id$                  * <. id   Shift id
    $E+E*id              $                    id .> $   Reduce E -> id
    $E+E*E               $                    * .> $    Reduce E -> E*E
    $E+E                 $                    + .> $    Reduce E -> E+E
    $E                   $                              ACCEPT

    Result: String is ACCEPTED

    (Try also:  (a + b) * c ^ d   -> ACCEPTED,   id + * id   -> REJECTED)
"""

import re

TERMINALS = ["id", "+", "-", "*", "/", "^", "(", ")", "$"]
OPS = {"+": (1, "L"), "-": (1, "L"), "*": (2, "L"), "/": (2, "L"), "^": (3, "R")}


def relation(a, b):
    """Return '<', '=', '>' or None (error) for top terminal a and input b."""
    if a == "id":
        return ">" if b in OPS or b in (")", "$") else None
    if a == ")":
        return ">" if b in OPS or b in (")", "$") else None
    if a == "(":
        if b == ")":
            return "="
        return "<" if b != "$" else None
    if a == "$":
        if b in ("$", ")"):
            return None
        return "<"
    # a is an operator
    if b in ("id", "("):
        return "<"
    if b in (")", "$"):
        return ">"
    pa, assoc = OPS[a]
    pb, _ = OPS[b]
    if pa > pb:
        return ">"
    if pa < pb:
        return "<"
    return ">" if assoc == "L" else "<"


SYM = {"<": "<.", "=": "=.", ">": ".>", None: "-"}


def print_table():
    print("Operator precedence relation table:")
    print(("       " + "".join(f"{t:<6}" for t in TERMINALS)).rstrip())
    for a in TERMINALS:
        print(f"{a:<7}" + "".join(f"{SYM[relation(a, b)]:<6}" for b in TERMINALS).rstrip())


def tokenize(text):
    toks = []
    for word, ch in re.findall(r"([A-Za-z_]\w*|\d+(?:\.\d+)?)|(\S)", text):
        if word:
            toks.append("id")
        elif ch in OPS or ch in "()":
            toks.append(ch)
        else:
            raise ValueError(f"illegal symbol '{ch}'")
    return toks + ["$"]


def reduce_handle(handle):
    """Check that the popped handle is a right side of the grammar."""
    s = "".join(handle)
    if s == "id":
        return "E -> id"
    if s == "(E)":
        return "E -> (E)"
    if len(handle) == 3 and handle[0] == "E" and handle[2] == "E" and handle[1] in OPS:
        return f"E -> E{handle[1]}E"
    return None


def parse(tokens):
    stack, i = ["$"], 0
    print(f"\n{'Stack':<20} {'Input':<20} {'Relation':<9} Action")
    print(f"{'-'*20} {'-'*20} {'-'*8}  {'-'*20}")
    while True:
        top = next(x for x in reversed(stack) if x != "E")       # top-most terminal
        b = tokens[i]
        st, inp = "".join(stack), "".join(tokens[i:])
        if top == "$" and b == "$":
            if stack == ["$", "E"]:
                print(f"{st:<20} {inp:<20} {'':<9} ACCEPT")
                return True
            print(f"{st:<20} {inp:<20} {'':<9} ERROR")
            return False
        rel = relation(top, b)
        relstr = f"{top} {SYM[rel]} {b}"
        if rel in ("<", "="):
            print(f"{st:<20} {inp:<20} {relstr:<9} Shift {b}")
            stack.append(b)
            i += 1
        elif rel == ">":
            # pop until the top terminal is <. the most recently popped terminal
            handle = []
            while len(stack) > 1:
                sym = stack.pop()
                handle.insert(0, sym)
                if sym != "E":
                    last_popped = sym
                    if stack[-1] == "E":          # take the left operand too
                        handle.insert(0, stack.pop())
                    new_top = next(x for x in reversed(stack) if x != "E")
                    if relation(new_top, last_popped) == "<":
                        break
            rule = reduce_handle(handle)
            if rule is None:
                print(f"{st:<20} {inp:<20} {relstr:<9} ERROR (no rule for {''.join(handle)})")
                return False
            print(f"{st:<20} {inp:<20} {relstr:<9} Reduce {rule}")
            stack.append("E")
        else:
            print(f"{st:<20} {inp:<20} {relstr:<9} ERROR")
            return False


def main():
    print_table()
    text = input("\nEnter the input string (e.g. id + id * id): ")
    try:
        tokens = tokenize(text)
    except ValueError as e:
        print("Error:", e)
        return
    ok = parse(tokens)
    print("\nResult: String is", "ACCEPTED" if ok else "REJECTED")


if __name__ == "__main__":
    main()
