"""Tests for the core functions. Run from the project folder:  python -m pytest

They pass once you implement circuits.py. Add your own tests.
"""

import circuits as cc


def xor_from_basic_gates():
    # x XOR y = (x OR y) AND NOT (x AND y); gates added in a scrambled order on purpose
    c = cc.Circuit(inputs=["x", "y"], outputs=["f"])
    c.add_gate("f", "AND", "o", "n")
    c.add_gate("n", "NOT", "a")
    c.add_gate("o", "OR", "x", "y")
    c.add_gate("a", "AND", "x", "y")
    return c


def test_evaluate_any_order():
    c = xor_from_basic_gates()
    assert [cc.evaluate(c, {"x": x, "y": y})["f"] for x in (0, 1) for y in (0, 1)] == [0, 1, 1, 0]


def test_truth_table_order():
    rows = cc.truth_table(xor_from_basic_gates())
    assert [ins for ins, _ in rows] == [(0, 0), (0, 1), (1, 0), (1, 1)]


def test_half_adder():
    rows = dict(cc.truth_table(cc.half_adder()))
    assert rows[(1, 1)] == (0, 1)       # 1 + 1 = 10 in binary: s = 0, c = 1
    assert rows[(1, 0)] == (1, 0)


def test_ripple_carry_adder():
    assert cc.verify_adder(cc.ripple_carry_adder(4), 4)


def test_sum_of_products():
    table = {"00": 0, "01": 1, "10": 1, "11": 1}           # x OR y
    c = cc.sum_of_products(["x", "y"], table)
    assert all(cc.evaluate(c, {"x": int(r[0]), "y": int(r[1])})[c.outputs[0]] == v for r, v in table.items())


# ---------------------------------------------------------------------------------------
# More tests (Part A: reading and evaluating)
# ---------------------------------------------------------------------------------------

import pytest
import theory as th


def test_read_circuit_any_order(tmp_path):
    f = tmp_path / "c.txt"
    f.write_text("INPUTS x y\nOUTPUTS f\nf = AND o n\nn = NOT a\no = OR x y\na = AND x y\n")
    c = cc.read_circuit(f)
    assert c.inputs == ["x", "y"] and c.outputs == ["f"]
    assert [outs for _, outs in cc.truth_table(c)] == [(0,), (1,), (1,), (0,)]


def test_read_circuit_with_comment(tmp_path):
    f = tmp_path / "c.txt"
    f.write_text("# Gates are listed in no particular order.\nINPUTS a b\nOUTPUTS f\nf = OR g1 b\ng1 = NOT a\n")
    c = cc.read_circuit(f)
    assert list(c.gates) == ["f", "g1"]
    assert [outs for _, outs in cc.truth_table(c)] == [(1,), (1,), (0,), (1,)]


def test_unknown_gate_type(tmp_path):
    f = tmp_path / "c.txt"
    f.write_text("INPUTS x\nOUTPUTS f\nf = FOO x\n")
    c = cc.read_circuit(f)
    with pytest.raises(ValueError):
        cc.evaluate(c, {"x": 1})


def test_evaluate_detects_loop():
    c = cc.Circuit(inputs=["x"], outputs=["f"])
    c.add_gate("f", "AND", "x", "g")
    c.add_gate("g", "NOT", "f")
    with pytest.raises(ValueError):
        cc.evaluate(c, {"x": 1})


def test_evaluate_missing_signal():
    c = cc.Circuit(inputs=["x"], outputs=["f"])
    c.add_gate("f", "AND", "x", "nowhere")
    with pytest.raises(ValueError):
        cc.evaluate(c, {"x": 1})


def test_truth_table_has_2_to_the_n_rows():
    for bits in (1, 2, 3, 4):
        c = cc.Circuit(inputs=[f"i{k}" for k in range(bits)], outputs=["f"])
        c.add_gate("f", "AND", "i0", "i0")
        assert len(cc.truth_table(c)) == 2 ** bits


def test_gate_count():
    assert cc.gate_count(xor_from_basic_gates()) == {"AND": 2, "NOT": 1, "OR": 1}


# ---------------------------------------------------------------------------------------
# Part B: adders
# ---------------------------------------------------------------------------------------

def test_half_adder_all_rows():
    rows = dict(cc.truth_table(cc.half_adder()))
    assert rows == {(0, 0): (0, 0), (0, 1): (1, 0), (1, 0): (1, 0), (1, 1): (0, 1)}


def test_full_adder_all_rows():
    for (x, y, cin), (s, cout) in cc.truth_table(cc.full_adder()):
        assert 2 * cout + s == x + y + cin


def test_adder_examples():
    c = cc.ripple_carry_adder(4)
    values = {"cin": 0}
    for i in range(4):
        values[f"x{i}"] = (7 >> i) & 1
        values[f"y{i}"] = (9 >> i) & 1
    out = cc.evaluate(c, values)
    # 7 + 9 = 16 = 1 0000: all sum bits 0, carry out 1
    assert [out[f"s{i}"] for i in range(4)] == [0, 0, 0, 0] and out["cout"] == 1


def test_adder_has_five_gates_per_bit():
    assert len(cc.ripple_carry_adder(4).gates) == 20


def test_verify_adder_finds_a_broken_adder():
    c = cc.ripple_carry_adder(4)
    c.gates["t2"] = ("OR", c.gates["t2"][1])      # break one gate: AND -> OR
    assert not cc.verify_adder(c, 4)


def test_adder_other_sizes():
    for bits in (1, 2, 3, 8):
        assert cc.verify_adder(cc.ripple_carry_adder(bits), bits)


# ---------------------------------------------------------------------------------------
# Part C: truth tables, sum of products, theory
# ---------------------------------------------------------------------------------------

def test_read_truth_tables(tmp_path):
    f = tmp_path / "t.txt"
    f.write_text("FUNCTION F x y\n00 0\n01 1\n10 1\n11 0\nFUNCTION G a\n0 1\n1 0\n")
    tables = cc.read_truth_tables(f)
    assert tables["F"] == (["x", "y"], {"00": 0, "01": 1, "10": 1, "11": 0})
    assert tables["G"] == (["a"], {"0": 1, "1": 0})


def test_sum_of_products_gate_count():
    # x AND y has one row with value 1: 0 NOT gates, 1 AND gate, no OR gate
    c = cc.sum_of_products(["x", "y"], {"00": 0, "01": 0, "10": 0, "11": 1})
    assert cc.gate_count(c) == {"AND": 1}
    # x XOR y has rows 01 and 10: 2 NOT, 2 AND, 1 OR
    c = cc.sum_of_products(["x", "y"], {"00": 0, "01": 1, "10": 1, "11": 0})
    assert cc.gate_count(c) == {"NOT": 2, "AND": 2, "OR": 1}


def test_sum_of_products_all_16_functions():
    for column, ok in th.check_all_functions(2):
        assert ok, column


def test_sum_of_products_all_256_functions_of_3_variables():
    for column, ok in th.check_all_functions(3):
        assert ok, column


def test_number_of_functions():
    for n in (1, 2, 3):
        assert len(th.all_functions(n)) == 2 ** (2 ** n)


def test_de_morgan():
    assert th.de_morgan() == (True, True)
