# P10 · Logic Circuit Simulator

A small simulator for digital circuits made of AND, OR, XOR and NOT gates. It reads circuits from text files, works out their truth tables, builds adders from gates, and builds circuits from truth tables.

Repository / team: [team number, members, link if you use Git]

## How to run

Needs Python 3.11 or newer. The solution itself uses only the standard library (matplotlib is only in `requirements.txt` in case you add plots).

```bash
python3 -m pip install -r requirements.txt   # installs pytest
python3 main.py                     # run every task on our team's data (the folder data/)
python3 -m pytest                   # run the tests
```

Our team's data (P10B) is in the folder `data/`.

## Files

| File | What it is |
| --- | --- |
| `main.py` | Runs all tasks on a data folder and prints the results |
| `circuits.py` | The simulator. Part A: reading and evaluating. Part B: adders. Part C: truth tables and sum of products |
| `theory.py` | The theory checks: 2^n rows, the 2^(2^n) Boolean functions, De Morgan's laws |
| `tests/test_circuits.py` | The tests (`python -m pytest`) |
| `data/` | Our team's data (P10B): circuit files and `truth_tables.txt` |
| `docs/` | Design document, report outline, AI use declaration, contribution forms |

## Data format

- `circuits/circuit_*.txt`: `INPUTS a b c`, `OUTPUTS f`, then one gate per line as `name = TYPE input1 [input2]`, with TYPE one of AND, OR, XOR (two inputs) or NOT (one input). Gates may be in any order. Lines starting with `#` are comments.
- `truth_tables.txt`: a line `FUNCTION name variables`, then one line per row, `bits value`.

## How it works, briefly

- A `Circuit` stores the input names, output names and a dictionary of gates (`name -> (type, inputs)`).
- `evaluate` goes through the gates again and again. A gate is calculated as soon as all of its inputs are known. If a whole pass calculates nothing, there is a loop or a missing signal and it raises an error.
- `truth_table` calls `evaluate` for all 2^n input combinations.
- Adders are circuits: a full adder is two half adders and an OR, and the 4-bit adder chains four full adders (the carry out of one bit is the carry in of the next).
- `sum_of_products` makes one AND-term for every row with value 1 (with a NOT gate for each 0 in the row) and joins the terms with OR gates.
