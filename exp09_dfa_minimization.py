"""
Experiment 9: Minimize a given DFA
----------------------------------
Method (Partition refinement / equivalence method):
  1. Remove states that cannot be reached from the start state.
  2. P0 = { final states, non-final states }
  3. Repeatedly split every group: two states stay together only if, for
     every input symbol, they go to states in the SAME group.
  4. Stop when no group splits (Pk == Pk+1). Each group = one new state.

HOW TO RUN:
    python exp09_dfa_minimization.py

SAMPLE INPUT:
    Enter states: A B C D E F G
    Enter input symbols: 0 1
    Enter start state: A
    Enter final states: C D E
    Enter transitions of each state in the order of symbols [0 1]:
    A: B C
    B: A D
    C: E F
    D: E F
    E: E F
    F: F F
    G: A G

SAMPLE OUTPUT:
    Unreachable states removed: G

    P0: {A,B,F} {C,D,E}
    P1: {A,B} {F} {C,D,E}
    P2: {A,B} {F} {C,D,E}
    (no change -> stop)

    Minimized DFA:
    State      | 0        | 1
    -----------+----------+---------
    ->[AB]     | [AB]     | [CDE]
    [F]        | [F]      | [F]
    *[CDE]     | [CDE]    | [F]

    Number of states: 7 -> 3
    (-> = start state, * = final state)
"""


def main():
    states = input("Enter states: ").split()
    symbols = input("Enter input symbols: ").split()
    start = input("Enter start state: ").strip()
    finals = set(input("Enter final states: ").split())
    print(f"Enter transitions of each state in the order of symbols {symbols}:")
    delta = {}
    for s in states:
        nxt = input(f"{s}: ").split()
        for a, t in zip(symbols, nxt):
            delta[(s, a)] = t

    # ---- step 1: remove unreachable states ----
    reachable, stack = {start}, [start]
    while stack:
        s = stack.pop()
        for a in symbols:
            t = delta[(s, a)]
            if t not in reachable:
                reachable.add(t)
                stack.append(t)
    removed = [s for s in states if s not in reachable]
    states = [s for s in states if s in reachable]
    print("\nUnreachable states removed:", " ".join(removed) if removed else "none")

    # ---- step 2: initial partition ----
    non_final = [s for s in states if s not in finals]
    final = [s for s in states if s in finals]
    partition = [g for g in (non_final, final) if g]

    def group_of(state, part):
        for i, g in enumerate(part):
            if state in g:
                return i

    def show(part):
        return " ".join("{" + ",".join(g) + "}" for g in part)

    print()
    k = 0
    print(f"P{k}: {show(partition)}")

    # ---- step 3: refine ----
    while True:
        new_partition = []
        for g in partition:
            buckets = {}
            for s in g:
                signature = tuple(group_of(delta[(s, a)], partition) for a in symbols)
                buckets.setdefault(signature, []).append(s)
            new_partition.extend(buckets.values())
        k += 1
        print(f"P{k}: {show(new_partition)}")
        if len(new_partition) == len(partition):
            print("(no change -> stop)")
            break
        partition = new_partition

    # ---- step 4: build minimized DFA ----
    name = {i: "[" + "".join(g) + "]" for i, g in enumerate(partition)}
    print("\nMinimized DFA:")
    print((f"{'State':<10} | " + " | ".join(f"{a:<8}" for a in symbols)).rstrip())
    print("-" * 11 + "+" + "+".join("-" * 10 for _ in symbols)[:-1])
    for i, g in enumerate(partition):
        rep = g[0]
        mark = ("->" if start in g else "") + ("*" if rep in finals else "")
        row = f"{mark + name[i]:<10} | " + " | ".join(
            f"{name[group_of(delta[(rep, a)], partition)]:<8}" for a in symbols)
        print(row.rstrip())

    print(f"\nNumber of states: {len(states) + len(removed)} -> {len(partition)}")
    print("(-> = start state, * = final state)")


if __name__ == "__main__":
    main()
