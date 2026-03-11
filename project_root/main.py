"""
Command-Line Interface (REPL) for the Calculator application.
Implements:
  - Decorator Design Pattern for dynamic help menu
  - Colorama for color-coded output
"""

import sys

try:
    from colorama import Fore, Style, init as colorama_init
    colorama_init(autoreset=True)
    HAS_COLOR = True
except ImportError:  # pragma: no cover
    HAS_COLOR = False

    class _Stub:
        def __getattr__(self, _):
            return ""

    Fore = _Stub()
    Style = _Stub()

from app.calculator import Calculator
from app.calculator_config import CalculatorConfig
from app.exceptions import CalculatorError, OperationError, ValidationError
from app.operations import OperationFactory


# ─── Decorator Pattern for Dynamic Help ─────────────────────────────────────

_registered_commands: list = []


def command(name: str, description: str):
    """
    Decorator that registers a handler function as a REPL command
    and adds it to the dynamic help menu.
    """
    def decorator(func):
        _registered_commands.append({"name": name, "description": description, "func": func})
        func._command_name = name
        func._command_description = description
        return func
    return decorator


def show_help():
    """Dynamically generate and display the help menu."""
    print(Fore.CYAN + "\n╔══════════════════════════════════════════════╗")
    print(Fore.CYAN + "║         Calculator — Available Commands       ║")
    print(Fore.CYAN + "╚══════════════════════════════════════════════╝")
    # Operations
    ops = OperationFactory.get_operations()
    print(Fore.YELLOW + "\n  Arithmetic Operations (usage: <op> <a> <b>):")
    for op in ops:
        print(f"    {Fore.GREEN}{op:<14}{Style.RESET_ALL}")
    print(Fore.YELLOW + "\n  Commands:")
    for cmd in _registered_commands:
        print(f"    {Fore.GREEN}{cmd['name']:<14}{Style.RESET_ALL} {cmd['description']}")
    print()


# ─── REPL Command Handlers ──────────────────────────────────────────────────

@command("history", "Display calculation history")
def cmd_history(calc: Calculator, _parts: list):
    history = calc.get_history()
    if not history:
        print(Fore.YELLOW + "No calculations in history.")
        return
    print(Fore.CYAN + f"\n  History ({len(history)} entries):")
    for i, entry in enumerate(history, 1):
        print(f"  {Fore.WHITE}{i:>3}. {entry}")
    print()


@command("clear", "Clear calculation history")
def cmd_clear(calc: Calculator, _parts: list):
    calc.clear_history()
    print(Fore.GREEN + "✓ History cleared.")


@command("undo", "Undo the last calculation")
def cmd_undo(calc: Calculator, _parts: list):
    if calc.undo():
        print(Fore.GREEN + "✓ Last calculation undone.")
    else:
        print(Fore.YELLOW + "Nothing to undo.")


@command("redo", "Redo the last undone calculation")
def cmd_redo(calc: Calculator, _parts: list):
    if calc.redo():
        print(Fore.GREEN + "✓ Calculation redone.")
    else:
        print(Fore.YELLOW + "Nothing to redo.")


@command("save", "Manually save history to CSV")
def cmd_save(calc: Calculator, _parts: list):
    try:
        calc.save_history()
        print(Fore.GREEN + "✓ History saved.")
    except CalculatorError as e:
        print(Fore.RED + f"✗ Save failed: {e}")


@command("load", "Load history from CSV")
def cmd_load(calc: Calculator, _parts: list):
    try:
        calc.load_history()
        print(Fore.GREEN + f"✓ History loaded ({len(calc.get_history())} entries).")
    except CalculatorError as e:
        print(Fore.RED + f"✗ Load failed: {e}")


@command("help", "Display this help menu")
def cmd_help(calc: Calculator, _parts: list):
    show_help()


@command("exit", "Exit the application")
def cmd_exit(calc: Calculator, _parts: list):
    print(Fore.CYAN + "Goodbye!")
    sys.exit(0)


# ─── Command registry lookup ─────────────────────────────────────────────────

def _build_command_map() -> dict:
    return {cmd["name"]: cmd["func"] for cmd in _registered_commands}


# ─── Main REPL ───────────────────────────────────────────────────────────────

def run_repl(calc: Calculator = None):  # pragma: no cover
    """Run the interactive REPL."""
    if calc is None:
        try:
            config = CalculatorConfig()
            calc = Calculator(config)
        except Exception as e:
            print(Fore.RED + f"Failed to initialize calculator: {e}")
            sys.exit(1)

    command_map = _build_command_map()
    operations = set(OperationFactory.get_operations())

    print(Fore.CYAN + "\n╔═══════════════════════════════════════╗")
    print(Fore.CYAN + "║   Advanced Calculator — Type 'help'   ║")
    print(Fore.CYAN + "╚═══════════════════════════════════════╝\n")

    while True:
        try:
            raw = input(Fore.CYAN + "calc> " + Style.RESET_ALL).strip()
        except (EOFError, KeyboardInterrupt):
            print()
            cmd_exit(calc, [])

        if not raw:
            continue

        parts = raw.split()
        verb = parts[0].lower()

        # Check built-in commands first
        if verb in command_map:
            command_map[verb](calc, parts)
            continue

        # Check arithmetic operations
        if verb in operations:
            if len(parts) != 3:
                print(Fore.RED + f"✗ Usage: {verb} <number> <number>")
                continue
            try:
                result = calc.calculate(verb, parts[1], parts[2])
                print(Fore.GREEN + f"  = {result}")
            except (ValidationError, OperationError) as e:
                print(Fore.RED + f"✗ Error: {e}")
            except CalculatorError as e:
                print(Fore.RED + f"✗ Calculator error: {e}")
            continue

        print(Fore.YELLOW + f"Unknown command: '{verb}'. Type 'help' for available commands.")


if __name__ == "__main__":  # pragma: no cover
    run_repl()