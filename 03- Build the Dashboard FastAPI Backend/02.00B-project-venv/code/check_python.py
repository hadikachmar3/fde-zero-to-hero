"""02.00B: check which Python runs this project."""

# * Built in: sys describes the interpreter running this file; no installation needed.
import sys

print("Python:", sys.version.split()[0])
print("Interpreter:", sys.executable)
print("Virtual environment:", sys.prefix != sys.base_prefix)
