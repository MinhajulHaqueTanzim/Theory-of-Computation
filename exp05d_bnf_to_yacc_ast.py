"""
Experiment 5(d): Convert BNF rules into YACC form and generate an
                 Abstract Syntax Tree (AST)
-----------------------------------------------------------------
BNF rules of the small language:

    <stmt>   ::= <id> = <expr> ;
    <expr>   ::= <expr> + <term> | <expr> - <term> | <term>
    <term>   ::= <term> * <factor> | <term> / <factor> | <factor>
    <factor> ::= ( <expr> ) | <id> | <num>

Same rules in YACC form (with AST-building actions):

    %token ID NUM
    %%
    stmt   : ID '=' expr ';'      { $$ = node("=", leaf($1), $3); }
           | expr ';'             { $$ = $1; }
           ;
    expr   : expr '+' term        { $$ = node("+", $1, $3); }
           | expr '-' term        { $$ = node("-", $1, $3); }
           | term                 { $$ = $1; }
           ;
    term   : term '*' factor      { $$ = node("*", $1, $3); }
           | term '/' factor      { $$ = node("/", $1, $3); }
           | factor               { $$ = $1; }
           ;
    factor : '(' expr ')'         { $$ = $2; }
           | ID                   { $$ = leaf($1); }
           | NUM                  { $$ = leaf($1); }
           ;
    %%

The program prints the YACC rules, then parses the input statement and prints
the AST as a tree plus its prefix (pre-order) and postfix (post-order) forms.
(The ';' at the end is optional when you type the input.)

HOW TO RUN:
    python exp05d_bnf_to_yacc_ast.py

SAMPLE INPUT:
    x = a + b * (c - 4) / d;

SAMPLE OUTPUT:
    (YACC rules are printed first, then:)

    Abstract Syntax Tree:
    =
    ├── x
    └── +
        ├── a
        └── /
            ├── *
            │   ├── b
            │   └── -
            │       ├── c
            │       └── 4
            └── d

    Prefix  (pre-order) : = x + a / * b - c 4 d
    Postfix (post-order): x a b c 4 - * d / + =
"""

import re

YACC_RULES = """stmt   : ID '=' expr ';'      { $$ = node("=", leaf($1), $3); }
       | expr ';'             { $$ = $1; }
       ;
expr   : expr '+' term        { $$ = node("+", $1, $3); }
       | expr '-' term        { $$ = node("-", $1, $3); }
       | term                 { $$ = $1; }
       ;
term   : term '*' factor      { $$ = node("*", $1, $3); }
       | term '/' factor      { $$ = node("/", $1, $3); }
       | factor               { $$ = $1; }
       ;
factor : '(' expr ')'         { $$ = $2; }
       | ID                   { $$ = leaf($1); }
       | NUM                  { $$ = leaf($1); }
       ;"""


class Node:
    def __init__(self, value, left=None, right=None):
        self.value, self.left, self.right = value, left, right

    def children(self):
        return [c for c in (self.left, self.right) if c is not None]


def lexer(text):
    toks = []
    for num, ident, ch in re.findall(r"(\d+(?:\.\d+)?)|([A-Za-z_]\w*)|(\S)", text):
        if num:
            toks.append(("NUM", num))
        elif ident:
            toks.append(("ID", ident))
        elif ch in "+-*/()=;":
            toks.append((ch, ch))
        else:
            raise SyntaxError(f"illegal character '{ch}'")
    if not toks or toks[-1][0] != ";":
        toks.append((";", ";"))          # ';' is optional for the user
    toks.append(("$", "$"))
    return toks


class Parser:
    def __init__(self, toks):
        self.t, self.i = toks, 0

    def peek(self, k=0):
        return self.t[self.i + k][0]

    def expect(self, typ):
        if self.peek() != typ:
            raise SyntaxError(f"expected '{typ}' but found '{self.t[self.i][1]}'")
        val = self.t[self.i][1]
        self.i += 1
        return val

    def stmt(self):
        if self.peek() == "ID" and self.peek(1) == "=":
            name = self.expect("ID")
            self.expect("=")
            e = self.expr()
            node = Node("=", Node(name), e)
        else:
            node = self.expr()
        self.expect(";")
        self.expect("$")
        return node

    def expr(self):
        node = self.term()
        while self.peek() in ("+", "-"):
            op = self.expect(self.peek())
            node = Node(op, node, self.term())
        return node

    def term(self):
        node = self.factor()
        while self.peek() in ("*", "/"):
            op = self.expect(self.peek())
            node = Node(op, node, self.factor())
        return node

    def factor(self):
        if self.peek() == "(":
            self.expect("(")
            node = self.expr()
            self.expect(")")
            return node
        if self.peek() in ("ID", "NUM"):
            return Node(self.expect(self.peek()))
        raise SyntaxError(f"unexpected '{self.t[self.i][1]}'")


def print_tree(node, prefix="", is_last=True, is_root=True):
    if is_root:
        print(node.value)
    else:
        print(prefix + ("└── " if is_last else "├── ") + node.value)
    kids = node.children()
    for idx, child in enumerate(kids):
        new_prefix = "" if is_root else prefix + ("    " if is_last else "│   ")
        print_tree(child, new_prefix, idx == len(kids) - 1, False)


def preorder(n):
    return [n.value] + sum((preorder(c) for c in n.children()), [])


def postorder(n):
    return sum((postorder(c) for c in n.children()), []) + [n.value]


def main():
    print("YACC form of the BNF rules:\n")
    print(YACC_RULES)
    text = input("\nEnter a statement (e.g. x = a + b * c;): ")
    try:
        ast = Parser(lexer(text)).stmt()
    except SyntaxError as e:
        print("Syntax error:", e)
        return
    print("\nAbstract Syntax Tree:")
    print_tree(ast)
    print("\nPrefix  (pre-order) :", " ".join(preorder(ast)))
    print("Postfix (post-order):", " ".join(postorder(ast)))


if __name__ == "__main__":
    main()
