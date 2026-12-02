"""
Experiment 2: NFA that recognizes Identifiers, Constants and Operators
----------------------------------------------------------------------
One combined NFA is built. From the start state q0 there are
epsilon (e) moves into three sub-NFAs:

    q0 --e--> q1   (identifier part)
    q0 --e--> q3   (constant part)
    q0 --e--> q8   (operator part)

  Identifier : q1 --letter/_--> q2 ,  q2 --letter/digit/_--> q2         final: q2
  Constant   : q3 --digit--> q4 , q4 --digit--> q4                      final: q4 (integer)
               q3 --digit--> q5 , q5 --digit--> q5 , q5 --.--> q6       (non-deterministic on digit)
               q6 --digit--> q7 , q7 --digit--> q7                      final: q7 (real)
  Operator   : q8 --+ - * / % = < > ! & |--> q9                         final: q9
               q9 --= + - & |--> q10                                     final: q10 (two-char op)
               (only valid pairs are accepted, e.g. ==, <=, ++, &&)

The NFA is simulated by keeping a SET of current states
(after taking epsilon-closure at every step).

HOW TO RUN:
    python exp02_nfa_recognizer.py

SAMPLE INPUT  (tokens separated by spaces, one line):
    sum _count1 9abc 25 3.14 5. + <= ++ =! a_b

SAMPLE OUTPUT:
    Token: sum
      States: {q0,q1,q3,q8} -s-> {q2} -u-> {q2} -m-> {q2}
      Result: IDENTIFIER
    Token: _count1
      States: {q0,q1,q3,q8} -_-> {q2} -c-> {q2} -o-> {q2} -u-> {q2} -n-> {q2} -t-> {q2} -1-> {q2}
      Result: IDENTIFIER
    Token: 9abc
      States: {q0,q1,q3,q8} -9-> {q4,q5} -a-> {}
      Result: NOT ACCEPTED (invalid token)
    Token: 25
      States: {q0,q1,q3,q8} -2-> {q4,q5} -5-> {q4,q5}
      Result: CONSTANT (integer)
    Token: 3.14
      States: {q0,q1,q3,q8} -3-> {q4,q5} -.-> {q6} -1-> {q7} -4-> {q7}
      Result: CONSTANT (real)
    Token: 5.
      States: {q0,q1,q3,q8} -5-> {q4,q5} -.-> {q6}
      Result: NOT ACCEPTED (invalid token)
    Token: +
      States: {q0,q1,q3,q8} -+-> {q9}
      Result: OPERATOR
    Token: <=
      States: {q0,q1,q3,q8} -<-> {q9} -=-> {q10}
      Result: OPERATOR
    Token: ++
      States: {q0,q1,q3,q8} -+-> {q9} -+-> {q10}
      Result: OPERATOR
    Token: =!
      States: {q0,q1,q3,q8} -=-> {q9} -!-> {q10}
      Result: NOT ACCEPTED (not a valid 2-char operator)
    Token: a_b
      States: {q0,q1,q3,q8} -a-> {q2} -_-> {q2} -b-> {q2}
      Result: IDENTIFIER
"""

EPS = "e"
OP_CHARS = set("+-*/%=<>!&|")
VALID_TWO_CHAR = {"==", "!=", "<=", ">=", "++", "--", "&&", "||", "+=", "-=", "*=", "/="}


def char_class(c):
    """Map an input character to the symbol used in the transition table."""
    if c.isalpha():
        return "letter"
    if c.isdigit():
        return "digit"
    if c == "_":
        return "_"
    if c == ".":
        return "."
    if c in OP_CHARS:
        return "op"
    return "other"


# transition table: (state, symbol) -> set of next states
NFA = {
    ("q0", EPS): {"q1", "q3", "q8"},
    # identifier
    ("q1", "letter"): {"q2"}, ("q1", "_"): {"q2"},
    ("q2", "letter"): {"q2"}, ("q2", "digit"): {"q2"}, ("q2", "_"): {"q2"},
    # constant (non-deterministic choice on the first digit)
    ("q3", "digit"): {"q4", "q5"},
    ("q4", "digit"): {"q4"},
    ("q5", "digit"): {"q5"}, ("q5", "."): {"q6"},
    ("q6", "digit"): {"q7"},
    ("q7", "digit"): {"q7"},
    # operator
    ("q8", "op"): {"q9"},
    ("q9", "op"): {"q10"},
}

FINAL = {"q2": "IDENTIFIER", "q4": "CONSTANT (integer)",
         "q7": "CONSTANT (real)", "q9": "OPERATOR", "q10": "OPERATOR"}


def eps_closure(states):
    stack, closure = list(states), set(states)
    while stack:
        s = stack.pop()
        for t in NFA.get((s, EPS), set()):
            if t not in closure:
                closure.add(t)
                stack.append(t)
    return closure


def move(states, symbol):
    result = set()
    for s in states:
        result |= NFA.get((s, symbol), set())
    return result


def fmt(states):
    return "{" + ",".join(sorted(states, key=lambda x: int(x[1:]))) + "}"


def simulate(token):
    current = eps_closure({"q0"})
    trace = fmt(current)
    for c in token:
        current = eps_closure(move(current, char_class(c)))
        trace += f" -{c}-> {fmt(current)}"
        if not current:
            break
    # extra check for two-character operators (only valid pairs accepted)
    if "q10" in current and token not in VALID_TWO_CHAR:
        return trace, "NOT ACCEPTED (not a valid 2-char operator)"
    finals = [FINAL[s] for s in current if s in FINAL]
    return trace, (finals[0] if finals else "NOT ACCEPTED (invalid token)")


def main():
    line = input("Enter tokens separated by spaces: ")
    for tok in line.split():
        trace, result = simulate(tok)
        print(f"Token: {tok}")
        print(f"  States: {trace}")
        print(f"  Result: {result}")


if __name__ == "__main__":
    main()
