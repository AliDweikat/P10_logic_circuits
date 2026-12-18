"""P10 · Logic Circuit Simulator.

A circuit has input names, output names and gates. Each gate has a name, a type
(AND, OR, XOR with two inputs; NOT with one) and the names of its inputs, which are
circuit inputs or other gates. Signals are 0 or 1. A circuit is a directed acyclic
graph of gates: evaluate it in topological order (compare P6).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from itertools import product


@dataclass
class Circuit:
    inputs: list[str]
    outputs: list[str]
    gates: dict[str, tuple[str, list[str]]] = field(default_factory=dict)   # name -> (type, inputs)

    def add_gate(self, name: str, gate_type: str, *args: str) -> str:
        """Add a gate and return its name, so that circuits can be built in code."""
        if name in self.gates or name in self.inputs:
            raise ValueError(f"duplicate signal name {name!r}")
        self.gates[name] = (gate_type, list(args))
        return name


def read_circuit(path) -> Circuit:
    """Read 'INPUTS a b c', 'OUTPUTS f', then gate lines 'name = TYPE x [y]' (any order)."""
    
    with open(path, "r") as file:
        content = file.read()

    lines = content.splitlines()

    inputs = []
    outputs = []

    for line in lines:
        parts = line.split()

        if not parts or parts[0].startswith("#"):   # skip empty lines and comments
            continue

        if parts[0] == "INPUTS":
            inputs = parts[1:]

        elif parts[0] == "OUTPUTS":
            outputs = parts[1:]

    circuit = Circuit(inputs, outputs)

    for line in lines:
        parts = line.split()

        if not parts or parts[0].startswith("#"):
            continue

        if parts[0] in ("INPUTS", "OUTPUTS"):
            continue

        name = parts[0]  
        gate_type = parts[2]
        gate_inputs = parts[3:]

        circuit.add_gate(name, gate_type, *gate_inputs) 

    return circuit  
    
    #raise NotImplementedError("read_circuit")


def evaluate(circuit: Circuit, values: dict[str, int]) -> dict[str, int]:  # takes
    """The value of every output for the given input values (0 or 1).

    The gates may be listed in any order: evaluate them in topological order.
    """
    
    """what we want to do here is add all of the gates and then cheack if we can do them
        
        if we can we do it and then remove it from the lis tso we dont do it again
        until were done with it
    """
        #name is the name of the output like g4
        #gate_info is both for the gate type and its inputs
        #so we somehow need to go over every gate and amke sure we have theyre inputs
        
    known = dict(values)                 # copy, so we don't change the dict we were given
    remaining = dict(circuit.gates)      # a copy too, because we delete from it
    while remaining:
        done_something = False
        for name, (gate_kind, gate_inputs) in list(remaining.items()):
            if all(i in known for i in gate_inputs): # all inputs known?
                a = known[gate_inputs[0]]
                if gate_kind == "AND":
                    result = a & known[gate_inputs[1]]
                elif gate_kind == "OR":
                    result = a | known[gate_inputs[1]]
                elif gate_kind == "XOR":
                    result = a ^ known[gate_inputs[1]]
                elif gate_kind == "NOT":
                    result = 1 - a
                else:
                    raise ValueError(f"unknown gate type {gate_kind!r}")

                # is there a better way to do this insted of all ifs?

                known[name] = result
                del remaining[name]
                done_something = True

        if not done_something:
            # a whole pass where no gate could be done: there is a loop or a missing input
            raise ValueError(f"cannot evaluate gates {list(remaining)}")

    results = {}
    for out in circuit.outputs:
        results[out] = known[out]
    return results


def truth_table(circuit: Circuit) -> list[tuple[tuple[int, ...], tuple[int, ...]]]:
    """All 2^n rows as (input bits, output bits), inputs in the order of circuit.inputs,
    rows in the order 00..0, 00..1, ..., 11..1."""
    rows = []
    for bits in product((0, 1), repeat=len(circuit.inputs)):
        out = evaluate(circuit, dict(zip(circuit.inputs, bits)))
        rows.append((bits, tuple(out[o] for o in circuit.outputs)))
    return rows


def gate_count(circuit: Circuit) -> dict[str, int]:
    """How many gates of each type."""
    counts = {}
    for gate_type, _ in circuit.gates.values():
        counts[gate_type] = counts.get(gate_type, 0) + 1
    return counts


def half_adder() -> Circuit:
    """Inputs x, y; outputs s = x XOR y, c = x AND y."""
    c = Circuit(inputs=["x", "y"], outputs=["s", "c"])
    c.add_gate("s", "XOR", "x", "y")
    c.add_gate("c", "AND", "x", "y")
    return c


def full_adder() -> Circuit:
    """Inputs x, y, cin; outputs s = x XOR y XOR cin, cout = x·y + cin·(x XOR y)."""
    c = Circuit(inputs=["x", "y", "cin"], outputs=["s", "cout"])
    c.add_gate("p", "XOR", "x", "y")          # first half adder: sum
    c.add_gate("g", "AND", "x", "y")          # first half adder: carry
    c.add_gate("s", "XOR", "p", "cin")        # second half adder: sum
    c.add_gate("t", "AND", "p", "cin")        # second half adder: carry
    c.add_gate("cout", "OR", "g", "t")
    return c


def ripple_carry_adder(bits: int = 4) -> Circuit:
    """Inputs x0..x3, y0..y3 (bit 0 is the least significant) and cin;
    outputs s0..s3 and cout. Chain full adders."""
    xs = [f"x{i}" for i in range(bits)]
    ys = [f"y{i}" for i in range(bits)]
    c = Circuit(inputs=xs + ys + ["cin"],
                outputs=[f"s{i}" for i in range(bits)] + ["cout"])

    carry = "cin"                              # the carry going into bit i
    for i in range(bits):
        c.add_gate(f"p{i}", "XOR", xs[i], ys[i])
        c.add_gate(f"g{i}", "AND", xs[i], ys[i])
        c.add_gate(f"s{i}", "XOR", f"p{i}", carry)
        c.add_gate(f"t{i}", "AND", f"p{i}", carry)
        # the carry out of the last bit is the circuit's cout
        carry_out = "cout" if i == bits - 1 else f"c{i + 1}"
        c.add_gate(carry_out, "OR", f"g{i}", f"t{i}")
        carry = carry_out
    return c


def verify_adder(circuit: Circuit, bits: int = 4) -> bool:
    """Compare with integer addition for all 2^(2*bits + 1) inputs."""
    for x in range(2 ** bits):
        for y in range(2 ** bits):
            for cin in (0, 1):
                values = {"cin": cin}
                for i in range(bits):
                    values[f"x{i}"] = (x >> i) & 1
                    values[f"y{i}"] = (y >> i) & 1
                out = evaluate(circuit, values)

                total = out["cout"] << bits           # the carry out is the bit above the sum bits
                for i in range(bits):
                    total += out[f"s{i}"] << i
                if total != x + y + cin:
                    return False
    return True


def read_truth_tables(path) -> dict[str, tuple[list[str], dict[str, int]]]:
    """Read truth_tables.txt: function name -> (variables, {"010": 1, ...})."""
    tables = {}
    current = None
    with open(path) as file:
        for raw in file:
            line = raw.split("#")[0].strip()
            if line == "":
                continue
            words = line.replace(",", " ").split()
            if words[0] == "FUNCTION":
                name = words[1]
                variables = words[2:]
                tables[name] = (variables, {})
                current = name
            else:
                if current is None:
                    raise ValueError(f"row before any FUNCTION line: {line}")
                bits, value = words[0], int(words[1])
                tables[current][1][bits] = value
    return tables


def sum_of_products(variables: list[str], table: dict[str, int]) -> Circuit:
    """A circuit for the function: the OR of one product term per input row with value 1."""
    circuit = Circuit(inputs=list(variables), outputs=[])
    used = set(variables)
    counter = 0

    def new_gate(gate_type, *args):
        """Add a gate with a fresh name g1, g2, ..."""
        nonlocal counter
        counter += 1
        while f"g{counter}" in used:
            counter += 1
        name = f"g{counter}"
        used.add(name)
        return circuit.add_gate(name, gate_type, *args)

    terms = []
    for bits, value in table.items():
        if value != 1:
            continue
        # one signal per variable: the variable itself for a 1, its NOT for a 0
        literals = []
        for var, bit in zip(variables, bits):
            if bit == "1":
                literals.append(var)
            else:
                literals.append(new_gate("NOT", var))
        term = literals[0]
        for lit in literals[1:]:
            term = new_gate("AND", term, lit)
        terms.append(term)

    if not terms:
        # the function is always 0: x AND (NOT x) is 0 for every input
        not_x = new_gate("NOT", variables[0])
        terms = [new_gate("AND", variables[0], not_x)]

    result = terms[0]
    for term in terms[1:]:
        result = new_gate("OR", result, term)

    circuit.outputs = [result]
    return circuit


# --- extensions (optional) ------------------------------------------------------

def to_nand_only(circuit: Circuit) -> Circuit:
    """(b) An equivalent circuit that uses only NAND gates."""
    raise NotImplementedError("to_nand_only")


def depth(circuit: Circuit) -> int:
    """(c) The number of gates on the longest path from an input to an output."""
    raise NotImplementedError("depth")
