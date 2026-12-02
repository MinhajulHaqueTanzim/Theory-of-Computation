"""
Experiment 7: Convert an NFA with epsilon transitions to an NFA
              without epsilon transitions
---------------------------------------------------------------
Method:
  1. Find e-closure(q) for every state q.
  2. New transition:  d'(q, a) = e-closure( d( e-closure(q), a ) )
  3. New final states: every q whose e-closure contains an old final state.
  4. Start state stays the same.

Write epsilon as  e  in the input.

HOW TO RUN:
    python exp07_enfa_to_nfa.py

SAMPLE INPUT:   (NFA for a*b*c* : q0 -e-> q1 -e-> q2)
    Enter states: q0 q1 q2
    Enter input symbols (do not include e): a b c
    Enter start state: q0
    Enter final states: q2
    Enter number of transitions: 5
    q0 a q0
    q0 e q1
    q1 b q1
    q1 e q2
    q2 c q2

SAMPLE OUTPUT:
    e-closures:
      e-closure(q0) = {q0, q1, q2}
      e-closure(q1) = {q1, q2}
      e-closure(q2) = {q2}

    NFA without epsilon transitions:
    State      | a            | b            | c
    -----------+--------------+--------------+-------------
    ->*q0      | {q0,q1,q2}   | {q1,q2}      | {q2}
    *q1        | {}           | {q1,q2}      | {q2}
    *q2        | {}           | {}           | {q2}

    Start state : q0
    Final states: {q0, q1, q2}
    (-> = start state, * = final state)
"""

EPS = "e"


def natural_key(s):
    digits = "".join(ch for ch in s if ch.isdigit())
    return (s.rstrip("0123456789"), int(digits) if digits else -1, s)


def eps_closure(states, trans):
    closure, stack = set(states), list(states)
    while stack:
        s = stack.pop()
        for t in trans.get((s, EPS), set()):
            if t not in closure:
                closure.add(t)
                stack.append(t)
    return closure


def fmt(states, sep=","):
    return "{" + sep.join(sorted(states, key=natural_key)) + "}"


def main():
    states = input("Enter states: ").split()
    symbols = [s for s in input("Enter input symbols (do not include e): ").split() if s != EPS]
    start = input("Enter start state: ").strip()
    finals = set(input("Enter final states: ").split())
    n = int(input("Enter number of transitions: "))
    print("Enter each transition as:  from  symbol  to")
    trans = {}
    for _ in range(n):
        frm, sym, to = input().split()
        trans.setdefault((frm, sym), set()).add(to)

    closure = {q: eps_closure({q}, trans) for q in states}

    print("\ne-closures:")
    for q in states:
        print(f"  e-closure({q}) = {fmt(closure[q], ', ')}")

    # build new transition table
    new_trans = {}
    for q in states:
        for a in symbols:
            reach = set()
            for p in closure[q]:
                reach |= trans.get((p, a), set())
            new_trans[(q, a)] = eps_closure(reach, trans)

    new_finals = {q for q in states if closure[q] & finals}

    print("\nNFA without epsilon transitions:")
    header = f"{'State':<10} | " + " | ".join(f"{a:<12}" for a in symbols)
    print(header.rstrip())
    print("-" * 11 + "+" + "+".join("-" * 14 for _ in symbols)[:-1])
    for q in states:
        mark = ("->" if q == start else "") + ("*" if q in new_finals else "")
        row = f"{mark + q:<10} | " + " | ".join(f"{fmt(new_trans[(q, a)]):<12}" for a in symbols)
        print(row.rstrip())

    print("\nStart state :", start)
    print("Final states:", fmt(new_finals, ", "))
    print("(-> = start state, * = final state)")


if __name__ == "__main__":
    main()
