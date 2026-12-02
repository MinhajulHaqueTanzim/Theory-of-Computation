"""
Experiment 6: Find the epsilon-closure of all states of an NFA with
              epsilon (e) transitions
-------------------------------------------------------------------
epsilon-closure(q) = q itself + every state reachable from q using only
epsilon moves. It is computed with a stack (depth-first search).

Write the epsilon symbol as  e  in the input.

HOW TO RUN:
    python exp06_epsilon_closure.py

SAMPLE INPUT:
    Enter number of transitions: 7
    q0 e q1
    q0 e q2
    q1 a q3
    q2 b q4
    q3 e q5
    q4 e q5
    q5 e q0

    (States are collected automatically from the transitions.)

SAMPLE OUTPUT:
    States found: q0 q1 q2 q3 q4 q5

    e-closure(q0) = {q0, q1, q2}
    e-closure(q1) = {q1}
    e-closure(q2) = {q2}
    e-closure(q3) = {q0, q1, q2, q3, q5}
    e-closure(q4) = {q0, q1, q2, q4, q5}
    e-closure(q5) = {q0, q1, q2, q5}
"""

EPS = "e"


def natural_key(s):
    """Sort q2 before q10."""
    digits = "".join(ch for ch in s if ch.isdigit())
    return (s.rstrip("0123456789"), int(digits) if digits else -1, s)


def epsilon_closure(state, trans):
    closure, stack = {state}, [state]
    while stack:
        s = stack.pop()
        for t in trans.get((s, EPS), set()):
            if t not in closure:
                closure.add(t)
                stack.append(t)
    return closure


def main():
    n = int(input("Enter number of transitions: "))
    print("Enter each transition as:  from_state  symbol  to_state   (use e for epsilon)")
    trans, states = {}, []
    for _ in range(n):
        frm, sym, to = input().split()
        trans.setdefault((frm, sym), set()).add(to)
        for s in (frm, to):
            if s not in states:
                states.append(s)

    states.sort(key=natural_key)
    print("\nStates found:", " ".join(states), "\n")
    for s in states:
        cl = sorted(epsilon_closure(s, trans), key=natural_key)
        print(f"e-closure({s}) = {{{', '.join(cl)}}}")


if __name__ == "__main__":
    main()
