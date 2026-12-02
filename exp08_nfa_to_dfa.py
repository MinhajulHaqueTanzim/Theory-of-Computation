"""
Experiment 8: Convert an NFA to a DFA (Subset Construction)
-----------------------------------------------------------
Each DFA state is a SET of NFA states.
  1. DFA start = {NFA start}  (its e-closure, if e-moves exist)
  2. For each new DFA state S and each symbol a:
         T = e-closure( union of d(q, a) for q in S )
     If T is new, add it to the list of unprocessed DFA states.
  3. A DFA state is final if it contains any NFA final state.
The empty set {} becomes the dead/trap state.
(Epsilon moves written as  e  are also handled.)

HOW TO RUN:
    python exp08_nfa_to_dfa.py

SAMPLE INPUT:  (NFA accepting strings over {a,b} that end with "ab")
    Enter NFA states: q0 q1 q2
    Enter input symbols: a b
    Enter start state: q0
    Enter final states: q2
    Enter number of transitions: 4
    q0 a q0
    q0 b q0
    q0 a q1
    q1 b q2

SAMPLE OUTPUT:
    DFA Transition Table:
    DFA State   NFA States      | a      | b
    ----------  --------------  +--------+--------
    ->A         {q0}            | B      | A
    B           {q0,q1}         | B      | C
    *C          {q0,q2}         | B      | A

    Start state : A
    Final states: C
    (-> = start state, * = final state)
"""

from collections import deque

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
    return frozenset(closure)


def fmt(states):
    return "{" + ",".join(sorted(states, key=natural_key)) + "}"


def dfa_name(i):
    """0->A, 1->B, ... 25->Z, 26->A1 ..."""
    return chr(65 + i % 26) + (str(i // 26) if i >= 26 else "")


def main():
    input("Enter NFA states: ")  # states list (only for clarity, not required)
    symbols = [s for s in input("Enter input symbols: ").split() if s != EPS]
    start = input("Enter start state: ").strip()
    finals = set(input("Enter final states: ").split())
    n = int(input("Enter number of transitions: "))
    print("Enter each transition as:  from  symbol  to   (e = epsilon)")
    trans = {}
    for _ in range(n):
        frm, sym, to = input().split()
        trans.setdefault((frm, sym), set()).add(to)

    start_set = eps_closure({start}, trans)
    names = {start_set: dfa_name(0)}
    order = [start_set]
    dfa = {}
    queue = deque([start_set])

    while queue:
        S = queue.popleft()
        for a in symbols:
            reach = set()
            for q in S:
                reach |= trans.get((q, a), set())
            T = eps_closure(reach, trans)
            if T not in names:
                names[T] = dfa_name(len(names))
                order.append(T)
                queue.append(T)
            dfa[(S, a)] = T

    print("\nDFA Transition Table:")
    print((f"{'DFA State':<11} {'NFA States':<15} | " + " | ".join(f"{a:<6}" for a in symbols)).rstrip())
    print(f"{'-'*10:<11} {'-'*14:<15} +" + "+".join("-" * 8 for _ in symbols))
    for S in order:
        mark = ("->" if S == start_set else "") + ("*" if S & finals else "")
        nfa_states = fmt(S) if S else "{} (dead)"
        row = f"{mark + names[S]:<11} {nfa_states:<15} | " + \
              " | ".join(f"{names[dfa[(S, a)]]:<6}" for a in symbols)
        print(row.rstrip())

    print("\nStart state :", names[start_set])
    print("Final states:", ", ".join(names[S] for S in order if S & finals))
    print("(-> = start state, * = final state)")


if __name__ == "__main__":
    main()
