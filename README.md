# The gist

Python code that improves on and optimizes Python code. Incomplete computer science project from Fall of 2024.

# Coverage

- Compile-time evaluation
- Dead code elimination
- Tail recursion optimization

Implementations that were considered but were not ultimately included due to time:

- Frequency reduction
- Strength reduction
- Common subexpression elimination

# How does it work?

The code in optimize.py includes a 'tokenize' library that reduces the input code down into Token objects, defined by a class that includes a line of code's string, line number, and nest level. Currently, the 'optimizer' is more of a detector for unoptimized code.

Most of the optimization is dealt with nests, defined as any part of code defined within a 'block' usuaslly preceding a Python keyword. Python determines a nest with indents and de-dents within the code.