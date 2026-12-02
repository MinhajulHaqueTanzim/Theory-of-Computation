"""
Experiment 14: Loop Unrolling
-----------------------------
Loop unrolling is a loop optimization: the body is copied k times inside
the loop, so the loop runs about n/k times. This reduces the number of
condition tests and jumps (loop overhead). If n is not a multiple of k, a
small "remainder loop" runs the leftover iterations.

    for (i = 0; i < n; i++)          for (i = 0; i + (k-1) < n; i += k) {
        BODY(i);              ==>        BODY(i); BODY(i+1); ... BODY(i+k-1);
                                     }
                                     for (; i < n; i++)  BODY(i);   // remainder

The program prints the original and unrolled loop, then RUNS both and shows
that the result is the same while the number of condition checks drops.

The loop body is ONE statement that uses the loop variable i and an
accumulator variable s (s starts at the value you give).

HOW TO RUN:
    python exp14_loop_unrolling.py

SAMPLE INPUT:
    Enter number of iterations (n): 10
    Enter unroll factor (k): 4
    Enter loop body using i and s (e.g. s = s + i * i): s = s + i * i
    Enter initial value of s: 0

SAMPLE OUTPUT:
    ---------- Original loop ----------
    s = 0;
    for (i = 0; i < 10; i++) {
        s = s + i * i;
    }

    ---------- Unrolled loop (factor 4) ----------
    s = 0;
    for (i = 0; i + 3 < 10; i += 4) {
        s = s + i * i;
        s = s + (i + 1) * (i + 1);
        s = s + (i + 2) * (i + 2);
        s = s + (i + 3) * (i + 3);
    }
    for (; i < 10; i++) {          // remainder loop
        s = s + i * i;
    }

    ---------- Execution comparison ----------
                          Original   Unrolled
    Final value of s      285        285
    Condition checks      11         6
    Loop-back jumps       10         4

    Both loops give the same result -> unrolling is correct.
    Loop overhead reduced by 45.5% (condition checks).
"""

import re


def substitute(body, offset):
    """Replace the variable i with (i + offset) in the body."""
    if offset == 0:
        return body
    return re.sub(r"\bi\b", f"(i + {offset})", body)


def run_original(n, body, s0):
    env = {"s": s0, "i": 0}
    checks = jumps = 0
    env["i"] = 0
    while True:
        checks += 1
        if not env["i"] < n:
            break
        exec(body, {}, env)
        env["i"] += 1
        jumps += 1
    return env["s"], checks, jumps


def run_unrolled(n, k, bodies, body, s0):
    env = {"s": s0, "i": 0}
    checks = jumps = 0
    unrolled_code = "\n".join(bodies)
    while True:                              # main unrolled loop
        checks += 1
        if not env["i"] + (k - 1) < n:
            break
        exec(unrolled_code, {}, env)
        env["i"] += k
        jumps += 1
    while True:                              # remainder loop
        checks += 1
        if not env["i"] < n:
            break
        exec(body, {}, env)
        env["i"] += 1
        jumps += 1
    return env["s"], checks, jumps


def main():
    n = int(input("Enter number of iterations (n): "))
    k = int(input("Enter unroll factor (k): "))
    body = input("Enter loop body using i and s (e.g. s = s + i * i): ").strip().rstrip(";")
    s0 = float(input("Enter initial value of s: "))
    s0 = int(s0) if s0.is_integer() else s0

    bodies = [substitute(body, j) for j in range(k)]

    print("\n---------- Original loop ----------")
    print(f"s = {s0};")
    print(f"for (i = 0; i < {n}; i++) {{")
    print(f"    {body};")
    print("}")

    print(f"\n---------- Unrolled loop (factor {k}) ----------")
    print(f"s = {s0};")
    print(f"for (i = 0; i + {k - 1} < {n}; i += {k}) {{")
    for b in bodies:
        print(f"    {b};")
    print("}")
    print(f"for (; i < {n}; i++) {{          // remainder loop")
    print(f"    {body};")
    print("}")

    r1, c1, j1 = run_original(n, body, s0)
    r2, c2, j2 = run_unrolled(n, k, bodies, body, s0)

    print("\n---------- Execution comparison ----------")
    print(f"{'':<22}{'Original':<11}Unrolled")
    print(f"{'Final value of s':<22}{str(r1):<11}{r2}")
    print(f"{'Condition checks':<22}{c1:<11}{c2}")
    print(f"{'Loop-back jumps':<22}{j1:<11}{j2}")
    if r1 == r2:
        print("\nBoth loops give the same result -> unrolling is correct.")
    else:
        print("\nResults differ! (check the loop body)")
    if c1:
        print(f"Loop overhead reduced by {100 * (c1 - c2) / c1:.1f}% (condition checks).")


if __name__ == "__main__":
    main()
