# Enhanced Calculator

An advanced command-line calculator for Module 5. The application uses a
modular Python package, pandas-backed CSV history, environment-based
configuration, and a pytest suite with 100% branch coverage enforced locally
and in GitHub Actions.

## Features

- REPL interface with `help`, `history`, `clear`, `undo`, `redo`, `save`,
  `load`, and `exit` commands.
- Arithmetic operations: `add`, `subtract`, `multiply`, `divide`, `power`,
  and `root`.
- Factory pattern for creating operation strategies from user commands.
- Strategy pattern for interchangeable arithmetic behavior.
- Observer pattern for logging and auto-saving calculation events.
- Memento pattern for undo and redo history snapshots.
- Facade pattern through the `Calculator` class, which coordinates validation,
  operations, observers, persistence, and history.
- pandas DataFrames for history management and CSV persistence.
- dotenv-powered configuration with validation and clear custom exceptions.

## Project Structure

```text
enhanced-calculator/
├── app/
│   ├── calculator.py
│   ├── calculator_repl.py
│   ├── calculation.py
│   ├── calculator_config.py
│   ├── calculator_memento.py
│   ├── exceptions.py
│   ├── history.py
│   ├── input_validators.py
│   └── operations.py
├── tests/
├── main.py
├── pytest.ini
├── requirements.txt
└── .github/workflows/python-app.yml
```

## Installation

```bash
git clone <your-repository-url>
cd enhanced-calculator
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file in the project root:

```bash
CALCULATOR_MAX_HISTORY_SIZE=100
CALCULATOR_AUTO_SAVE=true
CALCULATOR_DEFAULT_ENCODING=utf-8
```

Optional settings:

```bash
CALCULATOR_BASE_DIR=.
CALCULATOR_PRECISION=10
CALCULATOR_MAX_INPUT_VALUE=1e999
CALCULATOR_LOG_DIR=logs
CALCULATOR_HISTORY_DIR=history
CALCULATOR_HISTORY_FILE=history/calculator_history.csv
```

## Usage

```bash
python3 main.py
```

Example:

```text
Enhanced Calculator started. Type 'help' for commands.

Enter command: add
Enter numbers, or type 'cancel' to abort.
First number: 2
Second number: 3
Result: 5

Enter command: history
Calculation History:
1. add(2, 3) = 5

Enter command: exit
History saved.
Goodbye!
```

## Commands

- Basic operations: `add`, `subtract`, `multiply`, `divide`
- Advanced operations: `power`, `root`
- History: `history`, `clear`, `undo`, `redo`
- File operations: `save`, `load`
- Help and exit: `help`, `exit`

## Testing

Run the full suite:

```bash
pytest
```

`pytest.ini` enforces 100% statement and branch coverage for `app` and
`main.py`, and writes an HTML report to `htmlcov/`.

## Continuous Integration

GitHub Actions runs on pushes and pull requests to `main`. The workflow
installs dependencies from `requirements.txt` and runs `pytest`, so the build
fails if coverage drops below 100%.

## License

This project is licensed under the MIT License.

