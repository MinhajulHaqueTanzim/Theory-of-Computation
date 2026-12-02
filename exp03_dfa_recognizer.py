"""
Experiment 3: DFA that recognizes Identifiers, Constants and Operators
----------------------------------------------------------------------
A single DFA (exactly ONE next state for every state/input pair):

  State  letter/_   digit   .     op-char      Meaning
  -----  --------   -----   --    ----------   ---------------------
  S0     S1         S2      -     S5           start
  S1     S1         S1      -     -            identifier   (final)
  S2     -          S2      S3    -            integer      (final)
  S3     -          S4      -     -            "digits."    (not final)
  S4     -          S4      -     -            real number  (final)
  S5     -          -       -     S6*          1-char operator (final)
  S6     -          -       -     -            2-char operator (final)
  (* S5 -> S6 only for valid pairs: == != <= >= ++ -- && || += -= *= /=)
  "-" means the DEAD state (token rejected).

HOW TO RUN:
    python exp03_dfa_recognizer.py

SAMPLE INPUT (tokens separated by spaces):
    total x1 _tmp 1abc 100 45.75 7. * >= && =<

SAMPLE OUTPUT:
    Token      Path                                           Result
    ---------  ---------------------------------------------  ---------------------
    total      S0 -t-> S1 -o-> S1 -t-> S1 -a-> S1 -l-> S1     IDENTIFIER
    x1         S0 -x-> S1 -1-> S1                             IDENTIFIER
    _tmp       S0 -_-> S1 -t-> S1 -m-> S1 -p-> S1             IDENTIFIER
    1abc       S0 -1-> S2 -a-> DEAD                           REJECTED
    100        S0 -1-> S2 -0-> S2 -0-> S2                     CONSTANT (integer)
    45.75      S0 -4-> S2 -5-> S2 -.-> S3 -7-> S4 -5-> S4     CONSTANT (real)
    7.         S0 -7-> S2 -.-> S3                             REJECTED
    *          S0 -*-> S5                                     OPERATOR
    >=         S0 ->-> S5 -=-> S6                             OPERATOR
    &&         S0 -&-> S5 -&-> S6                             OPERATOR
    =<         S0 -=-> S5 -<-> DEAD                           REJECTED
"""

OP_CHARS = set("+-*/%=<>!&|")
VALID_PAIRS = {"==", "!=", "<=", ">=", "++", "--", "&&", "||", "+=", "-=", "*=", "/="}

FINAL = {"S1": "IDENTIFIER", "S2": "CONSTANT (integer)", "S4": "CONSTANT (real)",
         "S5": "OPERATOR", "S6": "OPERATOR"}


def delta(state, ch, prev):
    """DFA transition function. prev = previous character (for 2-char ops)."""
    if state == "S0":
        if ch.isalpha() or ch == "_":
            return "S1"
        if ch.isdigit():
            return "S2"
        if ch in OP_CHARS:
            return "S5"
    elif state == "S1":
        if ch.isalnum() or ch == "_":
            return "S1"
    elif state == "S2":
        if ch.isdigit():
            return "S2"
        if ch == ".":
            return "S3"
    elif state in ("S3", "S4"):
        if ch.isdigit():
            return "S4"
    elif state == "S5":
        if prev + ch in VALID_PAIRS:
            return "S6"
    return "DEAD"


def run_dfa(token):
    state, path, prev = "S0", "S0", ""
    for ch in token:
        state = delta(state, ch, prev)
        path += f" -{ch}-> {state}"
        prev = ch
        if state == "DEAD":
            break
    return path, FINAL.get(state, "REJECTED")


def main():
    line = input("Enter tokens separated by spaces: ")
    print(f"\n{'Token':<10} {'Path':<46} Result")
    print(f"{'-'*9:<10} {'-'*45:<46} {'-'*21}")
    for tok in line.split():
        path, result = run_dfa(tok)
        print(f"{tok:<10} {path:<46} {result}")


if __name__ == "__main__":
    main()
