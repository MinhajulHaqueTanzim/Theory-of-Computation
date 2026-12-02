r"""
Experiment 4: Lexical Analyzer using a Lex-style tool (Python version)
----------------------------------------------------------------------
The real Lex tool takes a list of  "pattern  { action }"  rules and builds a
scanner from them. Python's built-in `re` module lets us do exactly the same
thing: each rule below is a (TOKEN_NAME, regular_expression) pair, just like
the rules section of a .l file:

    %%
    "int"|"float"|"if"|...      { printf("KEYWORD"); }
    [a-zA-Z_][a-zA-Z0-9_]*      { printf("IDENTIFIER"); }
    [0-9]+\.[0-9]+              { printf("FLOAT CONSTANT"); }
    [0-9]+                      { printf("INTEGER CONSTANT"); }
    \"[^\"]*\"                  { printf("STRING"); }
    "=="|"<="|">="|"!="|...     { printf("RELATIONAL OPERATOR"); }
    [+\-*/%]                    { printf("ARITHMETIC OPERATOR"); }
    "="                         { printf("ASSIGNMENT OPERATOR"); }
    [(){}\[\];,]                { printf("SPECIAL SYMBOL"); }
    "//".*  |  "/*"...."*/"     { /* ignore comment */ }
    [ \t\n]+                    { /* ignore white space */ }
    .                           { printf("ERROR"); }
    %%

Like Lex, the rule listed first wins when two rules match the same text,
and the longest match is preferred because keywords use word boundaries.

HOW TO RUN:
    python exp04_lex_tool.py            (type code, end with a line: END)
    python exp04_lex_tool.py prog.c     (read from a file)

SAMPLE INPUT:
    /* simple program */
    int main() {
        float avg = 0.0;
        int n = 5;
        while (n != 0) { avg = avg + n / 2; n = n - 1; }
        printf("done");
        x = 3 @ 4;
    }
    END

SAMPLE OUTPUT:
    Line  Lexeme          Token
    ----  --------------  -------------------
    2     int             KEYWORD
    2     main            IDENTIFIER
    2     (               SPECIAL SYMBOL
    2     )               SPECIAL SYMBOL
    2     {               SPECIAL SYMBOL
    3     float           KEYWORD
    3     avg             IDENTIFIER
    3     =               ASSIGNMENT OPERATOR
    3     0.0             FLOAT CONSTANT
    3     ;               SPECIAL SYMBOL
    ...                   (one row per token)
    7     x               IDENTIFIER
    7     =               ASSIGNMENT OPERATOR
    7     3               INTEGER CONSTANT
    7     @               ERROR (unknown symbol)
    7     4               INTEGER CONSTANT
    7     ;               SPECIAL SYMBOL
    8     }               SPECIAL SYMBOL

    Symbol table (identifiers): main, avg, n, printf, x
    Total tokens: 49   Errors: 1
"""

import re
import sys

KEYWORDS = ["int", "float", "char", "double", "void", "if", "else", "while",
            "for", "do", "return", "break", "continue", "switch", "case"]

# ---- rules section (order matters, exactly like Lex) ----
RULES = [
    ("COMMENT",               r"//[^\n]*|/\*[\s\S]*?\*/"),
    ("NEWLINE",               r"\n"),
    ("WHITESPACE",            r"[ \t\r]+"),
    ("KEYWORD",               r"\b(?:" + "|".join(KEYWORDS) + r")\b"),
    ("IDENTIFIER",            r"[A-Za-z_][A-Za-z0-9_]*"),
    ("FLOAT CONSTANT",        r"\d+\.\d+"),
    ("INTEGER CONSTANT",      r"\d+"),
    ("STRING",                r"\"[^\"\n]*\""),
    ("RELATIONAL OPERATOR",   r"==|!=|<=|>=|<|>"),
    ("LOGICAL OPERATOR",      r"&&|\|\||!"),
    ("INC/DEC OPERATOR",      r"\+\+|--"),
    ("ARITHMETIC OPERATOR",   r"[+\-*/%]"),
    ("ASSIGNMENT OPERATOR",   r"="),
    ("SPECIAL SYMBOL",        r"[(){}\[\];,]"),
    ("ERROR",                 r"."),
]

MASTER = re.compile("|".join(f"(?P<T{i}>{pat})" for i, (_, pat) in enumerate(RULES)))


def lex(code):
    """yylex(): returns list of (line, lexeme, token)."""
    line, out = 1, []
    for m in MASTER.finditer(code):
        name = RULES[int(m.lastgroup[1:])][0]
        text = m.group()
        if name == "NEWLINE":
            line += 1
        elif name == "COMMENT":
            line += text.count("\n")
        elif name == "WHITESPACE":
            pass
        elif name == "ERROR":
            out.append((line, text, "ERROR (unknown symbol)"))
        else:
            out.append((line, text, name))
    return out


def read_source():
    if len(sys.argv) > 1:
        with open(sys.argv[1]) as f:
            return f.read()
    print("Enter the source code (type END on a new line to finish):")
    lines = []
    while True:
        try:
            ln = input()
        except EOFError:
            break
        if ln.strip() == "END":
            break
        lines.append(ln)
    return "\n".join(lines)


def main():
    tokens = lex(read_source())
    print("\nLine  Lexeme          Token")
    print("----  --------------  -------------------")
    for line, text, name in tokens:
        print(f"{line:<5} {text:<15} {name}")

    ids = []
    for _, text, name in tokens:
        if name == "IDENTIFIER" and text not in ids:
            ids.append(text)
    errors = sum(1 for t in tokens if t[2].startswith("ERROR"))
    print("\nSymbol table (identifiers):", ", ".join(ids))
    print(f"Total tokens: {len(tokens)}   Errors: {errors}")


if __name__ == "__main__":
    main()
