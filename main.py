"""P10 · Logic Circuit Simulator: run every core task on a data folder.

    python main.py --data data            # your team's data
"""

import argparse
from pathlib import Path

import circuits as cc
import theory as th


def task(title, fn, *args):
    print(f"\n=== {title} ===")
    try:
        fn(*args)
    except NotImplementedError as e:
        print(f"[TODO] not implemented yet: {e}")


def print_table(circuit):
    print(" ".join(circuit.inputs), "|", " ".join(circuit.outputs))
    for ins, outs in cc.truth_table(circuit):
        print(" ".join(map(str, ins)), "|", " ".join(map(str, outs)))


def given_circuits(data: Path):
    for f in sorted((data / "circuits").glob("*.txt")):
        c = cc.read_circuit(f)
        print(f"\n{f.name}: {len(c.gates)} gates {cc.gate_count(c)}")
        print_table(c)


def adders(_data: Path):
    print("half adder:")
    print_table(cc.half_adder())
    print("\nfull adder:")
    print_table(cc.full_adder())
    rca = cc.ripple_carry_adder(4)
    print(f"\n4-bit ripple-carry adder: {len(rca.gates)} gates {cc.gate_count(rca)}")
    print("agrees with integer addition on all 2^9 inputs:", cc.verify_adder(rca, 4))


def sop(data: Path):
    for name, (variables, table) in cc.read_truth_tables(data / "truth_tables.txt").items():
        c = cc.sum_of_products(variables, table)
        ok = all(cc.evaluate(c, dict(zip(variables, map(int, row))))[c.outputs[0]] == v for row, v in table.items())
        print(f"{name}: sum-of-products circuit with {len(c.gates)} gates {cc.gate_count(c)}, correct: {ok}")


def theory(data: Path):
    # 1. n inputs give 2^n rows
    for f in sorted((data / "circuits").glob("*.txt")):
        c = cc.read_circuit(f)
        print(f"{f.name}: {len(c.inputs)} inputs, {len(cc.truth_table(c))} rows, 2^n = {2 ** len(c.inputs)}, ok: {th.rows_match(c)}")

    # 2. the 2^(2^n) Boolean functions; list the 16 for n = 2
    for n in (1, 2, 3):
        print(f"n = {n}: {len(th.all_functions(n))} functions, 2^(2^{n}) = {2 ** (2 ** n)}")
    print("\nthe 16 functions of x, y (columns for rows 00 01 10 11), each rebuilt with a sum of products:")
    for column, ok in th.check_all_functions(2):
        print(" ", "".join(map(str, column)), f"{th.NAMES_2[column]:<14}", "circuit correct:", ok)

    # 3. De Morgan
    law1, law2 = th.de_morgan()
    print("\nDe Morgan: NOT(a AND b) = NOT a OR NOT b:", law1)
    print("De Morgan: NOT(a OR b) = NOT a AND NOT b:", law2)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", default="data", help="data folder (default: data)")
    data = Path(ap.parse_args().data)
    if not (data / "truth_tables.txt").exists():
        print(f"No data found in the folder '{data}'.")
        print("Put your team's data (circuits/ and truth_tables.txt) in a folder called data.")
        return
    task("Truth tables of the given circuits", given_circuits, data)
    task("Half adder, full adder and 4-bit adder", adders, data)
    task("Sum-of-products circuits for your functions", sop, data)
    task("Theory checks", theory, data)


if __name__ == "__main__":
    main()
