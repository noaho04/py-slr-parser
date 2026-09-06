# Simple SLR Parser

A simple SLR(1) parser in Python. Reads an input file and builds a parse
tree, or reports the position of the first syntax error.

## Usage

    python main.py sample_inputs/sample_input.txt

Input is whitespace-separated tokens. See `sample_inputs/` for examples,
including `error_sample.txt`, which demonstrates error reporting.
