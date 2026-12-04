# Langauge

Langauge is an experimental interpreter for a small programming language named UPRM-Edge. It is implemented in Python and includes a lexer, parser, AST nodes, interpreter, variable environment, arrays, functions, control flow, and basic memory-budget annotations.

The repository contains the interpreter source, language grammar documentation, and `.uedge` example and test programs.

## Features

- Variables and assignments
- Integer, float, string, and boolean values
- Arithmetic and comparison operators
- `if`/`else`, `while`, and `for` statements
- Functions, arguments, and return values
- Arrays
- Print output
- Lexer and parser error reporting
- Memory-budget annotations and budget-related error handling

## Requirements

- Python 3
- PLY (Python Lex-Yacc)

If PLY is not installed, install it with:

```bash
pip install ply
```

## Running a Program

Run an `.uedge` source file with the interpreter entry point:

```bash
python src/main.py path/to/program.uedge
```

For example:

```bash
python src/main.py PL_Testing_Files/01_hello.uedge
```

The example prints:

```text
Hello, UPRM-Edge!
```

The repository also includes `src/deliverable.py`, a combined standalone version that can be run with:

```bash
python src/deliverable.py path/to/program.uedge
``>

## Example

```uedge
let message = "Hello, UPRM-Edge!";
print(message);

func add(a, b) {
    return a + b;
}

print(add(2, 3));
```

The language grammar is documented in [`docs/grammar.md`](docs/grammar.md).

## Project Structure

```text
src/
├── main.py                         # Interpreter entry point
├── deliverable.py                  # Combined standalone interpreter
├── UPRM_EdgeLexer.py               # Tokenization
├── UPRM_EdgeParser.py              # Parsing and AST construction
├── UPRM_EdgeASTNodes.py            # AST node definitions
├── UPRM_EdgeInterpreter.py         # Runtime evaluation
├── UPRM_EdgeEnvironment.py         # Variable and scope storage
└── UPRM_EdgeMemoryAwareObject.py   # Memory budget tracking

docs/
└── grammar.md                      # BNF grammar and token descriptions

PL_Testing_Files/                   # Core language examples and error cases
PL_Testing_Files2/                  # Additional expression, function, and error cases
Memory_Track_Files/                 # Memory-budget and allocation examples
```

## Testing

There is no automated test runner in the repository. The `.uedge` files under `PL_Testing_Files`, `PL_Testing_Files2`, and `Memory_Track_Files` can be used as manual test cases.

For example:

```bash
python src/main.py PL_Testing_Files/07_fizzbuzz.uedge
python src/main.py PL_Testing_Files2/05_recursion.uedge
python src/main.py Memory_Track_Files/01_buffer_report.uedge
```

Some test files intentionally demonstrate syntax or runtime errors.

## License

No license is currently specified for this repository.
