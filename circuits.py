"""P10 · Logic Circuit Simulator.

A circuit has input names, output names and gates. Each gate has a name, a type
(AND, OR, XOR with two inputs; NOT with one) and the names of its inputs, which are
circuit inputs or other gates. Signals are 0 or 1. A circuit is a directed acyclic
graph of gates: evaluate it in topological order (compare P6).
"""

from __future__ import annotations

from dataclasses import dataclass, field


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

        if not parts:
            continue

        if parts[0] == "INPUTS":
            inputs = parts[1:]

        elif parts[0] == "OUTPUTS":
            outputs = parts[1:]

    circuit = Circuit(inputs, outputs)

    for line in lines:
        parts = line.split()

        if not parts:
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
        
    remaining = circuit.gates.items()
    while remaining:
        
        for name, (gate_kind, gate_inputs) in remaining.items:
            if all(i in values for i in gate_inputs): # all inputs known?
        if gate_name == "AND":
            result = gate & b
        elif gate_name == "OR":
            result = a | b
        elif gate_name == "XOR":
            result = a ^ b
        elif gate_name == "NOT"
        
         # is there a better way to do this insted of all ifs?
        
        del remaining[name]

    results = {}
    
    return results 
    
    raise NotImplementedError("evaluate")


def truth_table(circuit: Circuit) -> list[tuple[tuple[int, ...], tuple[int, ...]]]:
    """All 2^n rows as (input bits, output bits), inputs in the order of circuit.inputs,
    rows in the order 00..0, 00..1, ..., 11..1."""
    
    raise NotImplementedError("truth_table")


def gate_count(circuit: Circuit) -> dict[str, int]:
    """How many gates of each type."""
    raise NotImplementedError("gate_count")


def half_adder() -> Circuit:
    """Inputs x, y; outputs s = x XOR y, c = x AND y."""
    raise NotImplementedError("half_adder")


def full_adder() -> Circuit:
    """Inputs x, y, cin; outputs s = x XOR y XOR cin, cout = x·y + cin·(x XOR y)."""
    raise NotImplementedError("full_adder")


def ripple_carry_adder(bits: int = 4) -> Circuit:
    """Inputs x0..x3, y0..y3 (bit 0 is the least significant) and cin;
    outputs s0..s3 and cout. Chain full adders."""
    raise NotImplementedError("ripple_carry_adder")


def verify_adder(circuit: Circuit, bits: int = 4) -> bool:
    """Compare with integer addition for all 2^(2*bits + 1) inputs."""
    raise NotImplementedError("verify_adder")


def read_truth_tables(path) -> dict[str, tuple[list[str], dict[str, int]]]:
    """Read truth_tables.txt: function name -> (variables, {"010": 1, ...})."""
    raise NotImplementedError("read_truth_tables")


def sum_of_products(variables: list[str], table: dict[str, int]) -> Circuit:
    """A circuit for the function: the OR of one product term per input row with value 1."""
    raise NotImplementedError("sum_of_products")


# --- extensions (optional) ------------------------------------------------------

def to_nand_only(circuit: Circuit) -> Circuit:
    """(b) An equivalent circuit that uses only NAND gates."""
    raise NotImplementedError("to_nand_only")


def depth(circuit: Circuit) -> int:
    """(c) The number of gates on the longest path from an input to an output."""
    raise NotImplementedError("depth")
