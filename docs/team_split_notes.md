# Who studies and checks which part (internal notes, not for submission)

The code in `circuits.py` is divided into three parts. The code was written with AI help, and that is declared in `ai_use_declaration.md`. So each of you takes one part and has to be able to **explain every line of it** at the demo fair, and **make a small change on request**. Do not put your name on a part you cannot explain. In the contribution form, write what you really did (for example "read, tested and extended Part B, wrote the report section on adders").

## Part A: reading and evaluating  (`read_circuit`, `evaluate`, `truth_table`, `gate_count`)
- Read the four functions and be able to explain why `evaluate` needs several passes.
- Be able to explain the error when there is a loop.
- Run `python -m pytest -k "evaluate or read_circuit or truth_table"`.
- Try this yourself: change `data/circuits/circuit_1.txt` (e.g. a different gate) and predict the truth table before you run it.
- Report: "Design and implementation" (data structures, topological order).

## Part B: adders  (`half_adder`, `full_adder`, `ripple_carry_adder`, `verify_adder`)
- Be able to draw a full adder (two half adders and an OR) and explain the carry chain.
- Be able to explain why `verify_adder` checks 2^9 = 512 cases.
- Try this yourself: break a gate in the adder and see `verify_adder` return False.
- Report: "Results on your data" (adders).

## Part C: truth tables, sum of products, theory  (`read_truth_tables`, `sum_of_products`, `theory.py`)
- Be able to explain how one AND-term per 1-row gives a correct circuit, and why an all-0 function needs a special case.
- Be able to explain the 2^(2^n) count (16 for n = 2) and De Morgan's laws.
- Try this yourself: count the gates of your own function F by hand (NOT, AND, OR) and compare with `main.py`.
- Report: "Mathematical background" and "Theory checks and experiments".

## Everyone
- Our data (P10B) is in `data/`. Run `python3 main.py`. Results in the report must come from this data.
- Together: report (4 to 6 pages, PDF), README, AI declaration, one contribution form each, zip as `team-XX.zip`.
