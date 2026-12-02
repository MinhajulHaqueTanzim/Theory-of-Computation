"""
Experiment 5(b): Recognize a valid variable (a letter followed by any
                 number of letters or digits)
----------------------------------------------------------------------
LEX part: every character is classified as LETTER, DIGIT or OTHER.

YACC specification that this program implements:

    %token LETTER DIGIT
    %%
    variable : LETTER rest          { printf("Valid variable\n"); }
             ;
    rest     : LETTER rest
             | DIGIT  rest
             | /* empty */
             ;
    %%

HOW TO RUN:
    python exp05b_valid_variable.py
    (enter one name per line, type exit to stop)

SAMPLE INPUT / OUTPUT:
    Variable: count
    Tokens : LETTER LETTER LETTER LETTER LETTER
    Result : Valid variable
    Variable: a1b2
    Tokens : LETTER DIGIT LETTER DIGIT
    Result : Valid variable
    Variable: 9lives
    Tokens : DIGIT LETTER LETTER LETTER LETTER LETTER
    Result : Invalid variable (must start with a letter)
    Variable: my_var
    Tokens : LETTER LETTER OTHER LETTER LETTER LETTER
    Result : Invalid variable (illegal character '_' at position 3)
    Variable: x
    Tokens : LETTER
    Result : Valid variable
    Variable: exit
"""


def lexer(word):
    toks = []
    for ch in word:
        if ch.isascii() and ch.isalpha():
            toks.append("LETTER")
        elif ch.isdigit():
            toks.append("DIGIT")
        else:
            toks.append("OTHER")
    return toks


def parse(tokens, word):
    """variable : LETTER rest ;   rest : LETTER rest | DIGIT rest | empty"""
    if not tokens:
        return "Invalid variable (empty input)"
    if tokens[0] != "LETTER":
        return "Invalid variable (must start with a letter)"
    for i in range(1, len(tokens)):           # rest
        if tokens[i] not in ("LETTER", "DIGIT"):
            return f"Invalid variable (illegal character '{word[i]}' at position {i + 1})"
    return "Valid variable"


def main():
    print("Enter variable names (type exit to stop)")
    while True:
        try:
            w = input("Variable: ").strip()
        except EOFError:
            break
        if w.lower() == "exit":
            break
        toks = lexer(w)
        print("Tokens :", " ".join(toks))
        print("Result :", parse(toks, w))


if __name__ == "__main__":
    main()
