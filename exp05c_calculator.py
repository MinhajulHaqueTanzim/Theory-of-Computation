"""
Experiment 5(c): Calculator using LEX and YACC (Python version)
----------------------------------------------------------------
LEX part   : turns the input line into tokens NUMBER, + - * / ^ ( ) and NAME.
YACC part  : grammar with precedence, each rule has a semantic action that
             computes the value ($$ = $1 + $3 etc.).

    %token NUMBER NAME
    %right '='
    %left '+' '-'
    %left '*' '/' '%'
    %right '^'
    %right UMINUS
    %%
    line : NAME '=' expr     { vars[$1] = $3; print($3); }
         | expr              { print($1); }
         ;
    expr : expr '+' expr     { $$ = $1 + $3; }
         | expr '-' expr     { $$ = $1 - $3; }
         | expr '*' expr     { $$ = $1 * $3; }
         | expr '/' expr     { if ($3 == 0) error; else $$ = $1 / $3; }
         | expr '%' expr     { $$ = $1 % $3; }
         | expr '^' expr     { $$ = pow($1, $3); }
         | '-' expr %prec UMINUS { $$ = -$2; }
         | '(' expr ')'      { $$ = $2; }
         | NUMBER            { $$ = $1; }
         | NAME              { $$ = vars[$1]; }
         ;
    %%

The parser is an operator-precedence (precedence-climbing) parser, which is
exactly how yacc resolves the %left / %right declarations above.
Variables can be stored and reused (e.g. x = 5, then x * 2).

HOW TO RUN:
    python exp05c_calculator.py
    (type an expression per line, type exit to stop)

SAMPLE INPUT / OUTPUT:
    >> 2 + 3 * 4
    = 14
    >> (2 + 3) * 4
    = 20
    >> 2 ^ 3 ^ 2
    = 512
    >> -5 + 10 / 4
    = -2.5
    >> 17 % 5
    = 2
    >> x = 7
    x = 7
    >> x * x - 1
    = 48
    >> 10 / (5 - 5)
    Error: division by zero
    >> 4 + * 2
    Error: syntax error near '*'
    >> y + 1
    Error: undefined variable 'y'
    >> exit
    Bye!
"""

import re

TOKEN_RE = re.compile(r"\s*(?:(\d+\.\d*|\.\d+|\d+)|([A-Za-z_]\w*)|(\S))")

# precedence and associativity (like %left / %right)
PREC = {"+": (1, "L"), "-": (1, "L"), "*": (2, "L"), "/": (2, "L"),
        "%": (2, "L"), "^": (3, "R")}

variables = {}


def lexer(text):
    tokens, pos = [], 0
    text = text.strip()
    while pos < len(text):
        m = TOKEN_RE.match(text, pos)
        num, name, ch = m.groups()
        if num:
            tokens.append(("NUMBER", float(num)))
        elif name:
            tokens.append(("NAME", name))
        elif ch in "+-*/%^()=":
            tokens.append((ch, ch))
        else:
            raise SyntaxError(f"illegal character '{ch}'")
        pos = m.end()
    tokens.append(("$", None))
    return tokens


class Calc:
    def __init__(self, tokens):
        self.t, self.i = tokens, 0

    def peek(self):
        return self.t[self.i][0]

    def take(self):
        tok = self.t[self.i]
        self.i += 1
        return tok

    def syntax_error(self):
        typ, val = self.t[self.i]
        near = "end of input" if typ == "$" else f"'{val if typ != 'NUMBER' else fmt(val)}'"
        raise SyntaxError(f"syntax error near {near}")

    def primary(self):
        typ, val = self.take()
        if typ == "NUMBER":
            return val
        if typ == "NAME":
            if val not in variables:
                raise NameError(f"undefined variable '{val}'")
            return variables[val]
        if typ == "-":                               # unary minus
            return -self.expr(3)
        if typ == "+":                               # unary plus
            return self.expr(3)
        if typ == "(":
            v = self.expr(1)
            if self.peek() != ")":
                self.syntax_error()
            self.take()
            return v
        self.i -= 1
        self.syntax_error()

    def expr(self, min_prec):
        left = self.primary()
        while self.peek() in PREC and PREC[self.peek()][0] >= min_prec:
            op = self.take()[0]
            prec, assoc = PREC[op]
            right = self.expr(prec + 1 if assoc == "L" else prec)
            left = apply(op, left, right)
        return left

    def line(self):
        # NAME '=' expr
        if self.peek() == "NAME" and self.t[self.i + 1][0] == "=":
            name = self.take()[1]
            self.take()
            value = self.expr(1)
            self.end()
            variables[name] = value
            return f"{name} = {fmt(value)}"
        value = self.expr(1)
        self.end()
        return f"= {fmt(value)}"

    def end(self):
        if self.peek() != "$":
            self.syntax_error()


def apply(op, a, b):
    if op == "+": return a + b
    if op == "-": return a - b
    if op == "*": return a * b
    if op == "/":
        if b == 0:
            raise ZeroDivisionError("division by zero")
        return a / b
    if op == "%":
        if b == 0:
            raise ZeroDivisionError("modulo by zero")
        return a % b
    if op == "^": return a ** b


def fmt(v):
    return str(int(v)) if float(v).is_integer() else str(round(v, 10))


def main():
    print("Simple Calculator (LEX + YACC style). Type exit to stop.")
    while True:
        try:
            s = input(">> ")
        except EOFError:
            break
        if s.strip().lower() == "exit":
            print("Bye!")
            break
        if not s.strip():
            continue
        try:
            print(Calc(lexer(s)).line())
        except (SyntaxError, ZeroDivisionError, NameError, OverflowError) as e:
            print("Error:", e)


if __name__ == "__main__":
    main()
