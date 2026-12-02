"""
Experiment 1: Lexical Analyzer (hand-written, character by character)
---------------------------------------------------------------------
Reads source code of a small C-like language and breaks it into tokens.
Redundant spaces, tabs and new lines are ignored. Comments (// and /* */)
are also skipped.

HOW TO RUN:
    python exp01_lexical_analyzer.py            (type the code, finish with a line: END)
    python exp01_lexical_analyzer.py input.c    (read the code from a file)

SAMPLE INPUT (typed in the terminal):
    int  main()
    {
        int a = 10,   b=20;
    	float c = a + b * 2.5;   // comment
        if (a >= b) c = c - 1;
    }
    END

SAMPLE OUTPUT:
    Line  Lexeme      Token
    ----  ----------  ----------------
    1     int         KEYWORD
    1     main        IDENTIFIER
    1     (           SPECIAL SYMBOL
    1     )           SPECIAL SYMBOL
    2     {           SPECIAL SYMBOL
    3     int         KEYWORD
    3     a           IDENTIFIER
    3     =           OPERATOR
    3     10          CONSTANT
    3     ,           SPECIAL SYMBOL
    3     b           IDENTIFIER
    3     =           OPERATOR
    3     20          CONSTANT
    3     ;           SPECIAL SYMBOL
    4     float       KEYWORD
    4     c           IDENTIFIER
    4     =           OPERATOR
    4     a           IDENTIFIER
    4     +           OPERATOR
    4     b           IDENTIFIER
    4     *           OPERATOR
    4     2.5         CONSTANT
    4     ;           SPECIAL SYMBOL
    5     if          KEYWORD
    5     (           SPECIAL SYMBOL
    5     a           IDENTIFIER
    5     >=          OPERATOR
    5     b           IDENTIFIER
    5     )           SPECIAL SYMBOL
    5     c           IDENTIFIER
    5     =           OPERATOR
    5     c           IDENTIFIER
    5     -           OPERATOR
    5     1           CONSTANT
    5     ;           SPECIAL SYMBOL
    6     }           SPECIAL SYMBOL

    Summary:
      KEYWORD         : 4
      IDENTIFIER      : 10
      OPERATOR        : 8
      CONSTANT        : 4
      SPECIAL SYMBOL  : 10
      Total tokens    : 36
"""

import sys

KEYWORDS = {
    "int", "float", "char", "double", "void", "if", "else", "while", "for",
    "do", "return", "break", "continue", "main", "long", "short", "switch",
    "case", "default", "const", "struct",
}
# "main" is treated as an identifier, so remove it from keywords
KEYWORDS.discard("main")

TWO_CHAR_OPS = {"==", "!=", "<=", ">=", "&&", "||", "++", "--", "+=", "-=", "*=", "/="}
ONE_CHAR_OPS = set("+-*/%=<>!&|")
SPECIAL = set("(){}[];,")


def tokenize(code):
    tokens = []          # list of (line, lexeme, token_type)
    i, n, line = 0, len(code), 1

    while i < n:
        ch = code[i]

        # 1. ignore redundant white space (space, tab, newline)
        if ch in " \t\r":
            i += 1
            continue
        if ch == "\n":
            line += 1
            i += 1
            continue

        # 2. skip comments
        if code.startswith("//", i):
            while i < n and code[i] != "\n":
                i += 1
            continue
        if code.startswith("/*", i):
            i += 2
            while i < n and not code.startswith("*/", i):
                if code[i] == "\n":
                    line += 1
                i += 1
            i += 2
            continue

        # 3. identifier or keyword
        if ch.isalpha() or ch == "_":
            start = i
            while i < n and (code[i].isalnum() or code[i] == "_"):
                i += 1
            word = code[start:i]
            tokens.append((line, word, "KEYWORD" if word in KEYWORDS else "IDENTIFIER"))
            continue

        # 4. numeric constant (integer or real)
        if ch.isdigit():
            start = i
            while i < n and code[i].isdigit():
                i += 1
            if i < n and code[i] == "." and i + 1 < n and code[i + 1].isdigit():
                i += 1
                while i < n and code[i].isdigit():
                    i += 1
            tokens.append((line, code[start:i], "CONSTANT"))
            continue

        # 5. string / character literal
        if ch in "\"'":
            quote, start = ch, i
            i += 1
            while i < n and code[i] != quote and code[i] != "\n":
                i += 1
            i += 1
            tokens.append((line, code[start:i], "STRING LITERAL"))
            continue

        # 6. operators (check two-char first)
        if code[i:i + 2] in TWO_CHAR_OPS:
            tokens.append((line, code[i:i + 2], "OPERATOR"))
            i += 2
            continue
        if ch in ONE_CHAR_OPS:
            tokens.append((line, ch, "OPERATOR"))
            i += 1
            continue

        # 7. special symbols
        if ch in SPECIAL:
            tokens.append((line, ch, "SPECIAL SYMBOL"))
            i += 1
            continue

        # 8. anything else is an error
        tokens.append((line, ch, "UNKNOWN"))
        i += 1

    return tokens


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
    code = read_source()
    tokens = tokenize(code)

    print("\nLine  Lexeme      Token")
    print("----  ----------  ----------------")
    for line, lex, typ in tokens:
        print(f"{line:<5} {lex:<11} {typ}")

    print("\nSummary:")
    order = ["KEYWORD", "IDENTIFIER", "OPERATOR", "CONSTANT",
             "SPECIAL SYMBOL", "STRING LITERAL", "UNKNOWN"]
    for t in order:
        c = sum(1 for tok in tokens if tok[2] == t)
        if c:
            print(f"  {t:<15} : {c}")
    print(f"  {'Total tokens':<15} : {len(tokens)}")


if __name__ == "__main__":
    main()
