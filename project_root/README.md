# Advanced Calculator Application

A command-line calculator built with Python featuring multiple design patterns, history management, logging, and CI/CD via GitHub Actions.

---

## Features

- 10 arithmetic operations: `add`, `subtract`, `multiply`, `divide`, `power`, `root`, `modulus`, `int_divide`, `percent`, `abs_diff`
- Undo/Redo with Memento pattern
- Auto-save history to CSV using pandas
- Logging to file
- Color-coded terminal output (colorama)
- Dynamic help menu via Decorator pattern
- Configuration via `.env` file
- 90%+ test coverage enforced in CI

---

## Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

---

## Configuration

Edit the `.env` file in the project root:

```env
CALCULATOR_LOG_DIR=logs
CALCULATOR_HISTORY_DIR=history
CALCULATOR_MAX_HISTORY_SIZE=100
CALCULATOR_AUTO_SAVE=true
CALCULATOR_PRECISION=10
CALCULATOR_MAX_INPUT_VALUE=1000000000000000
CALCULATOR_DEFAULT_ENCODING=utf-8
```

---

## Usage

```bash
python3 main.py
```

```
calc> add 5 3
  = 8.0
calc> history
calc> undo
calc> save
calc> help
calc> exit
```

---

## Testing

```bash
pytest tests/ -v
pytest --cov=app --cov-report=term-missing tests/
```

---

## Design Patterns

| Pattern | Location | Purpose |
|---|---|---|
| Factory | `operations.py` | Creates operation instances by name |
| Memento | `calculator_memento.py` | Undo/redo history states |
| Observer | `history.py` | Auto-logging and auto-save on each calculation |
| Decorator | `main.py` | Dynamically builds the help menu |

---

## Error Handling

| Exception | Raised When |
|---|---|
| `OperationError` | Division by zero, invalid root, etc. |
| `ValidationError` | Non-numeric or out-of-range input |
| `HistoryError` | CSV missing or malformed |
| `ConfigurationError` | Invalid `.env` values |