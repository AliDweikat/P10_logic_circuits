"""Theory checks for P10: row counts, the 2^(2^n) Boolean functions, De Morgan's laws."""

from itertools import product

import circuits as cc

# Names of the 16 functions of two variables x, y. The key is the output column for the rows
# 00, 01, 10, 11.
NAMES_2 = {
    (0, 0, 0, 0): "always 0",
    (0, 0, 0, 1): "x AND y",
    (0, 0, 1, 0): "x AND NOT y",
    (0, 0, 1, 1): "x",
    (0, 1, 0, 0): "NOT x AND y",
    (0, 1, 0, 1): "y",
    (0, 1, 1, 0): "x XOR y",
    (0, 1, 1, 1): "x OR y",
    (1, 0, 0, 0): "x NOR y",
    (1, 0, 0, 1): "x XNOR y",
    (1, 0, 1, 0): "NOT y",
    (1, 0, 1, 1): "x OR NOT y",
    (1, 1, 0, 0): "NOT x",
    (1, 1, 0, 1): "NOT x OR y",
    (1, 1, 1, 0): "x NAND y",
    (1, 1, 1, 1): "always 1",
}


def rows_match(circuit):
    """A circuit with n inputs has a truth table with exactly 2^n rows."""
    return len(cc.truth_table(circuit)) == 2 ** len(circuit.inputs)


def all_functions(n):
    """Every Boolean function of n variables, as its column of 2^n output bits."""
    return list(product((0, 1), repeat=2 ** n))


def build_from_column(column, variables):
    """A sum-of-products circuit for a function given as a column of outputs."""
    rows = ["".join(map(str, bits)) for bits in product((0, 1), repeat=len(variables))]
    table = dict(zip(rows, column))
    return cc.sum_of_products(variables, table)


def check_all_functions(n=2):
    """Enumerate all functions of n variables; build a circuit for each and check it.

    Returns a list of (column, circuit_is_correct)."""
    variables = ["x", "y", "z", "w"][:n]
    results = []
    for column in all_functions(n):
        circuit = build_from_column(column, variables)
        rebuilt = tuple(outs[0] for _, outs in cc.truth_table(circuit))
        results.append((column, rebuilt == column))
    return results


def de_morgan():
    """Check both of De Morgan's laws with gates. Returns (law 1 holds, law 2 holds)."""
    # law 1: NOT (a AND b) = (NOT a) OR (NOT b)
    left1 = cc.Circuit(["a", "b"], ["f"])
    left1.add_gate("t", "AND", "a", "b")
    left1.add_gate("f", "NOT", "t")
    right1 = cc.Circuit(["a", "b"], ["f"])
    right1.add_gate("na", "NOT", "a")
    right1.add_gate("nb", "NOT", "b")
    right1.add_gate("f", "OR", "na", "nb")

    # law 2: NOT (a OR b) = (NOT a) AND (NOT b)
    left2 = cc.Circuit(["a", "b"], ["f"])
    left2.add_gate("t", "OR", "a", "b")
    left2.add_gate("f", "NOT", "t")
    right2 = cc.Circuit(["a", "b"], ["f"])
    right2.add_gate("na", "NOT", "a")
    right2.add_gate("nb", "NOT", "b")
    right2.add_gate("f", "AND", "na", "nb")

    return (cc.truth_table(left1) == cc.truth_table(right1),
            cc.truth_table(left2) == cc.truth_table(right2))


def same_function(c1, c2):
    """True if two circuits with the same inputs give the same outputs on every row."""
    return cc.truth_table(c1) == cc.truth_table(c2)
