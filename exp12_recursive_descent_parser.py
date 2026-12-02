"""
Experiment 12: Recursive Descent Parser for an expression
---------------------------------------------------------
Grammar (left recursion removed):
    E  -> T E'
    E' -> + T E' | - T E' | #          (# = epsilon)
    T  -> F T'
    T' -> * F T' | / F T' | #
    F  -> ( E ) | id

One function is written for every non-terminal: E(), Eprime(), T(),
Tprime(), F(). Each function calls the others following the grammar.
Any identifier or number in the input is treated as the token "id".

HOW TO RUN:
    python exp12_recursive_descent_parser.py

SAMPLE INPUT:
    a + b * c

SAMPLE OUTPUT:
    Tokens: id + id * id $

    Derivation steps (function calls):
    E  -> T E'
      T  -> F T'
        F  -> id   [matched id]
        T' -> #
      E' -> + T E'   [matched +]
        T  -> F T'
          F  -> id   [matched id]
          T' -> * F T'   [matched *]
            F  -> id   [matched id]
            T' -> #
        E' -> #

    Result: The input string is ACCEPTED (valid expression)

ANOTHER INPUT:  a + * b
    ...
    Result: The input string is REJECTED (error at token '*', position 3)
"""

import re


class RDParser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0
        self.ok = True

    def look(self):
        return self.tokens[self.pos]

    def log(self, depth, rule, matched=""):
        line = "  " * depth + rule
        if matched:
            line = f"{line}   [matched {matched}]" if rule else f"{line}[matched {matched}]"
        print(line)

    def match(self, t):
        if self.look() == t:
            self.pos += 1
            return True
        raise SyntaxError

    # E -> T E'
    def E(self, d=0):
        self.log(d, "E  -> T E'")
        self.T(d + 1)
        self.Eprime(d + 1)

    # E' -> + T E' | - T E' | #
    def Eprime(self, d):
        if self.look() in ("+", "-"):
            op = self.look()
            self.match(op)
            self.log(d, f"E' -> {op} T E'", op)
            self.T(d + 1)
            self.Eprime(d + 1)
        else:
            self.log(d, "E' -> #")

    # T -> F T'
    def T(self, d):
        self.log(d, "T  -> F T'")
        self.F(d + 1)
        self.Tprime(d + 1)

    # T' -> * F T' | / F T' | #
    def Tprime(self, d):
        if self.look() in ("*", "/"):
            op = self.look()
            self.match(op)
            self.log(d, f"T' -> {op} F T'", op)
            self.F(d + 1)
            self.Tprime(d + 1)
        else:
            self.log(d, "T' -> #")

    # F -> ( E ) | id
    def F(self, d):
        if self.look() == "id":
            self.match("id")
            self.log(d, "F  -> id", "id")
        elif self.look() == "(":
            self.match("(")
            self.log(d, "F  -> ( E )", "(")
            self.E(d + 1)
            self.match(")")
            self.log(d + 1, "", ")")
        else:
            raise SyntaxError

    def parse(self):
        try:
            self.E()
            if self.look() != "$":
                raise SyntaxError
            return True, ""
        except SyntaxError:
            return False, f"error at token '{self.look()}', position {self.pos + 1}"


def tokenize(text):
    toks = []
    for word, ch in re.findall(r"([A-Za-z_]\w*|\d+(?:\.\d+)?)|(\S)", text):
        if word:
            toks.append("id")
        else:
            toks.append(ch)
    return toks + ["$"]


def main():
    text = input("Enter an expression (e.g. a + b * c): ")
    tokens = tokenize(text)
    print("\nTokens:", " ".join(tokens))
    print("\nDerivation steps (function calls):")
    ok, msg = RDParser(tokens).parse()
    if ok:
        print("\nResult: The input string is ACCEPTED (valid expression)")
    else:
        print(f"\nResult: The input string is REJECTED ({msg})")


if __name__ == "__main__":
    main()
