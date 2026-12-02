"""
Experiment 5(a): Recognize a valid arithmetic expression using + - * /
-----------------------------------------------------------------------
YACC specification that this program implements:

    %token NUMBER ID
    %left '+' '-'
    %left '*' '/'
    %%
    stmt : expr '\n'          { printf("Valid expression\n"); }
         ;
    expr : expr '+' term
         | expr '-' term
         | term
         ;
    term : term '*' factor
         | term '/' factor
         | factor
         ;
    factor : '(' expr ')'
           | ID
           | NUMBER
           ;
    %%

The LEX part (tokenizer) turns the input into ID / NUMBER / operator tokens,
and the parser below checks the grammar. Left recursion of the yacc rules
is written as loops (expr -> term { (+|-) term }).

HOW TO RUN:
    python exp05a_valid_arithmetic_expression.py
    (enter one expression per line, type exit to stop)

SAMPLE INPUT / OUTPUT:
    Expression: a+b*c
    Valid expression
    Expression: (x - 5) / (y + 2.5) * z
    Valid expression
    Expression: a+*b
    Invalid expression  (unexpected '*' at position 3)
    Expression: (a+b
    Invalid expression  (expected ')' at end of input)
    Expression: 3 4 +
    Invalid expression  (unexpected '4' at position 3)
    Expression: a % b
    Invalid expression  (illegal character '%')
    Expression: exit
"""

import re

TOKEN_RE = re.compile(r"\s*(?:(\d+(?:\.\d+)?)|([A-Za-z_]\w*)|(.))")


def lexer(text):
    """Returns list of (type, value, position). type: NUMBER, ID, or the char."""
    tokens, pos = [], 0
    text = text.rstrip()
    while pos < len(text):
        m = TOKEN_RE.match(text, pos)
        num, ident, ch = m.groups()
        col = m.start(m.lastindex) + 1
        if num:
            tokens.append(("NUMBER", num, col))
        elif ident:
            tokens.append(("ID", ident, col))
        elif ch in "+-*/()":
            tokens.append((ch, ch, col))
        else:
            raise SyntaxError(f"illegal character '{ch}'")
        pos = m.end()
    tokens.append(("$", "end of input", len(text) + 1))
    return tokens


class Parser:
    def __init__(self, tokens):
        self.tok, self.i = tokens, 0

    def look(self):
        return self.tok[self.i][0]

    def error(self, expected=None):
        typ, val, pos = self.tok[self.i]
        if expected:
            where = "at end of input" if typ == "$" else f"at position {pos}"
            raise SyntaxError(f"expected '{expected}' {where}")
        if typ == "$":
            raise SyntaxError("unexpected end of input")
        raise SyntaxError(f"unexpected '{val}' at position {pos}")

    def expr(self):                 # expr : expr '+' term | expr '-' term | term
        self.term()
        while self.look() in ("+", "-"):
            self.i += 1
            self.term()

    def term(self):                 # term : term '*' factor | term '/' factor | factor
        self.factor()
        while self.look() in ("*", "/"):
            self.i += 1
            self.factor()

    def factor(self):               # factor : '(' expr ')' | ID | NUMBER
        if self.look() in ("ID", "NUMBER"):
            self.i += 1
        elif self.look() == "(":
            self.i += 1
            self.expr()
            if self.look() != ")":
                self.error(")")
            self.i += 1
        else:
            self.error()

    def parse(self):                # stmt : expr '\n'
        self.expr()
        if self.look() != "$":
            self.error()


def check(text):
    try:
        Parser(lexer(text)).parse()
        return "Valid expression"
    except SyntaxError as e:
        return f"Invalid expression  ({e})"


def main():
    print("Enter arithmetic expressions (type exit to stop)")
    while True:
        try:
            s = input("Expression: ")
        except EOFError:
            break
        if s.strip().lower() == "exit":
            break
        if s.strip():
            print(check(s))


if __name__ == "__main__":
    main()
