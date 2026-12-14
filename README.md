<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=0:21384A,50:396685,100:79ADAD&height=210&section=header&text=Simple%20ATM%20System&fontSize=46&fontColor=FFFFFF&fontAlignY=38&desc=Interactive%20Python%20CLI%20ATM%20Simulator&descAlignY=58&descSize=17&animation=fadeIn" alt="Simple ATM System Header" width="100%" />
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11%2B-396685?style=for-the-badge&logo=python&logoColor=79ADAD&labelColor=21384A" alt="Python 3.11+" />
  <img src="https://img.shields.io/badge/Dependencies-Stdlib%20Only-396685?style=for-the-badge&labelColor=21384A" alt="Standard Library Only" />
  <img src="https://img.shields.io/badge/Interface-Interactive%20CLI-396685?style=for-the-badge&logo=gnubash&logoColor=79ADAD&labelColor=21384A" alt="Interactive CLI" />
  <img src="https://img.shields.io/badge/Storage-In--Memory-79ADAD?style=for-the-badge&labelColor=21384A" alt="In-Memory Storage" />
</p>

---

## 1. Overview

**Simple ATM System** (`simple_ATM_System`) is a lightweight, single-file Python command-line application that simulates a basic Automated Teller Machine (ATM) session.

Implemented in [`ATM_System.py`](ATM_System.py) using only the Python standard library, the program models cardholder accounts with a `cardHolder` class and walks a user through:

1. **Card lookup** against 5 preloaded in-memory demo accounts.
2. **PIN verification** with a 3-attempt counter.
3. **Interactive banking menu** supporting deposits, withdrawals (with a per-transaction ATM ceiling and balance check), balance inquiries, and session exit.

> **Note:** Account records and balance updates exist solely in memory for the lifetime of a single run and reset when the program terminates.

---

## 2. Features & Menu Operations

### Verified Implemented Features

- **Cardholder Account Model (`cardHolder`):** Stores `cardNum`, `pin`, `firstName`, `lastName`, and `balance` with getter/setter methods and a console `print_out()` helper (`ATM_System.py` lines 6–44).
- **Card Number Lookup:** Prompts for a debit card number in a loop until it matches one of the 5 preloaded in-memory `cardHolder` entries (`ATM_System.py` lines 87–106).
- **PIN Verification:** Validates the entered PIN against the matched cardholder with a counter tracking up to 3 attempts (`ATM_System.py` lines 109–120).
- **Interactive ATM Menu Loop:** Greets the authenticated user by first name and loops through the 4 implemented operations until exit (`ATM_System.py` lines 47–52, 126–145).
- **Deposit & Withdrawal Handling:** Updates the authenticated user's in-memory balance and prints the updated balance after each transaction (`ATM_System.py` lines 54–78).
- **Withdrawal Limits:** Enforces both a hardcoded per-transaction ATM limit of `100,000` and a balance sufficiency check before deducting funds (`ATM_System.py` lines 67–74).

### Operations & Menu Options

| Option | Menu Label | Handler | Verified Behavior (`ATM_System.py`) |
| :---: | :--- | :--- | :--- |
| **`1`** | `Deposit` | `deposit(current_user)` | Reads a `float` amount from `input()`, adds it to `current_user.balance`, and prints the deposit amount and new balance. |
| **`2`** | `Withdraw` | `withdraw(current_user)` | Reads a `float` amount from `input()`, verifies `amount <= 100000` and `balance >= amount`, subtracts it, and prints the new balance (or an insufficient-funds / ATM-limit message). |
| **`3`** | `Show Balance` | `check_balance(current_user)` | Prints the authenticated cardholder's current in-memory balance. |
| **`4`** | `Exit` | `break` | Exits the interactive menu loop and prints `Thank you.......`. |

> **Out of Scope (Not Implemented):** Account registration, fund transfers, PIN changes, transaction history/receipts, and persistent database/file storage are not implemented in this repository.

---

## 3. Tech Stack

| Layer | Technology | Details |
| :--- | :--- | :--- |
| **Language** | Python `3.11+` | Uses `from typing import Self` (introduced in Python 3.11 / PEP 673); verified on Python `3.12`. |
| **Standard Library** | `sys`, `typing` | `sys.exit` in `exit_program()`; `typing.Self` passed to `print_menu()`. |
| **External Packages** | None | Zero third-party dependencies. |
| **Interface** | Interactive CLI | Standard terminal I/O via `input()` and `print()`. |
| **Data Storage** | In-Memory `list` | 5 preloaded `cardHolder` instances initialized in `__main__`. |

---

## 4. Repository Structure

```text
simple_ATM_System/
├── ATM_System.py           # Single-file CLI app: cardHolder class, ATM operations, and __main__ entrypoint
├── README.md               # Branded project documentation
├── docs/
│   ├── code-review.md      # Initial line-referenced static code review (documentation only)
│   └── deep-review.md      # Deep code review: ATM logic, edge cases, error handling, and prioritized suggestions
└── tests/
    ├── __init__.py         # Test package marker
    └── test_atm_system.py  # Unit & expected-failure bug-characterization tests (synthetic fixtures)
```

---

## 5. Getting Started

### Prerequisites

- **Python 3.11 or higher** (required by `from typing import Self` on line 2 of `ATM_System.py`).

### Clone & Run

```bash
git clone https://github.com/omarek386/simple_ATM_System.git
cd simple_ATM_System
python3 ATM_System.py
```

> On Windows environments where `python3` is not aliased, run `python ATM_System.py`.

### Using the Demo Accounts

1. Before running, inspect `list_of_cardHolders` in [`ATM_System.py`](ATM_System.py) (lines 88–92) to pick one of the 5 preloaded demo cardholders (card number and PIN values are intentionally not reprinted in this README).
2. Enter the selected debit card number when prompted, then enter the corresponding PIN.
3. Choose an option (`1`–`4`) from the ATM menu. All balance changes stay in memory for the active session only.

---

## 6. Code Review Notes

> **Documentation-Only Audit:** The observations below come strictly from inspecting [`ATM_System.py`](ATM_System.py) as-is. **No code files were modified**, and no hardcoded demo card numbers or PINs are printed here. See [`docs/code-review.md`](docs/code-review.md) for the full line-by-line review.

### Strengths

- **Zero-dependency portability:** Runs directly on Python 3.11+ using only built-in modules (`sys`, `typing`).
- **Clear basic structure:** Encapsulates account state in `cardHolder` and isolates transaction functions (`deposit`, `withdraw`, `check_balance`) behind an `if __name__ == "__main__":` entrypoint.
- **Two-stage authentication & withdrawal checks:** Requires card matching before PIN verification (with a 3-attempt counter) and checks both an ATM per-transaction limit (`100,000`) and account balance before withdrawing.

### Security & Validation Risks

- **PIN Handling:**
  - Demo card numbers and PINs are hardcoded in plaintext in source code (`ATM_System.py` lines 88–92) with no hashing or salting.
  - PIN entry uses `input()` (line 112), echoing digits in plaintext on the terminal instead of masking with `getpass.getpass()`.
  - `cardHolder.print_out()` (line 41) prints the plaintext PIN if invoked.
  - PINs are stored/parsed as `int`, stripping leading zeros; card lookup (lines 96–106) has no attempt limit or exit option.
- **Input Validation:**
  - Non-numeric or empty PIN input raises an unhandled `ValueError` (line 112 has no `try`/`except`).
  - Card number input (line 98) is not `.strip()`ped, so surrounding whitespace fails matching.
  - Bare `except:` blocks (lines 59, 75, 77, 105, 132) catch `KeyboardInterrupt` (`Ctrl+C`) and `EOFError`, preventing clean exits on interrupt or closed stdin.
- **Balance Logic:**
  - **Negative/zero deposits (`deposit`, lines 54–60):** No `> 0` validation — negative inputs reduce the balance and bypass withdrawal limits and balance checks.
  - **Negative/zero withdrawals (`withdraw`, lines 62–78):** No `> 0` validation — negative inputs pass `<= 100000` and `balance >= withdraw`, then compute `balance - (-amount)`, **increasing the account balance during a withdrawal**.
  - **Non-finite floats:** `inf`, `-inf`, and `nan` pass `float()` parsing and can corrupt the account balance or trigger misleading error messages.
  - **Floating-point precision:** Currency math uses binary `float` rather than `decimal.Decimal`, and the `100,000` ATM limit is stateless rather than tracking a shared cash reserve.

### Edge Cases & Bugs

- **`TypeError` on 3rd wrong PIN (lines 3 & 118):** `exit_program()` accepts 0 arguments, but line 118 calls `exit_program(1)` — raising `TypeError` instead of exiting cleanly.
- **Stale menu `option` re-execution (lines 127–144):** Invalid non-numeric menu input prints an error in `except:` without resetting `option` or `continue`ing, causing the previous valid option (`1`–`3`) to execute again immediately (or printing two consecutive error messages when `option == 0`).
- **Avoidable Python 3.11+ constraint (lines 2, 47, 129):** `print_menu(self)` takes an unused `self` parameter, and line 129 passes `typing.Self` as a dummy argument, causing `ImportError` on Python `< 3.11`.
- **Minor quality items:** Parameter/variable shadowing (`cardHolder`, `deposit`, `withdraw`), redundant nested `try`/`except` in `withdraw()`, an unused placeholder `cardHolder("", "", "", "", "")`, and minor prompt typos (`"Welcom "`, `"trys!"`, `"no enough mony..."`).

### Suggested Improvements (Labeled — Not Applied)

- **`[Bug Fix]`** Align `exit_program(code: int = 0)` with `exit_program(1)` on line 118.
- **`[Bug Fix]`** Reset/skip dispatch via `continue` inside `except ValueError:` in the main menu loop so invalid input never replays a prior transaction.
- **`[Validation]`** Enforce `amount > 0` and `math.isfinite(amount)` in both `deposit()` and `withdraw()`, wrap PIN parsing in `try`/`except ValueError`, and `.strip()` card input.
- **`[Security]`** Replace hardcoded plaintext PINs with salted hashes stored externally, mask PIN entry with `getpass.getpass()`, treat PINs as strings (preserving leading zeros), and remove PIN output from `print_out()`.
- **`[Data Integrity]`** Switch monetary calculations from `float` to `decimal.Decimal` with 2-decimal formatting.
- **`[Maintainability]`** Replace bare `except:` blocks with specific exceptions (`ValueError`), remove unused `self` / `typing.Self` from `print_menu()`, and eliminate identifier shadowing.

Full details and line references: [`docs/code-review.md`](docs/code-review.md) · [`docs/deep-review.md`](docs/deep-review.md) · Automated tests: [`tests/test_atm_system.py`](tests/test_atm_system.py) (`python3 -m unittest discover -s tests -v`).

---

## 7. Author

**Omar Khalifa**

<p align="left">
  <a href="https://github.com/omarek386">
    <img src="https://img.shields.io/badge/GitHub-omarek386-396685?style=for-the-badge&logo=github&logoColor=79ADAD&labelColor=21384A" alt="GitHub" />
  </a>
  <a href="https://omarkhalifa.me">
    <img src="https://img.shields.io/badge/Website-omarkhalifa.me-396685?style=for-the-badge&labelColor=21384A" alt="Website" />
  </a>
  <a href="https://linkedin.omarkhalifa.me">
    <img src="https://img.shields.io/badge/LinkedIn-Omar%20Khalifa-396685?style=for-the-badge&logo=linkedin&logoColor=79ADAD&labelColor=21384A" alt="LinkedIn" />
  </a>
  <a href="mailto:omar@omarkhalifa.me">
    <img src="https://img.shields.io/badge/Email-omar%40omarkhalifa.me-79ADAD?style=for-the-badge&labelColor=21384A" alt="Email" />
  </a>
</p>

- **GitHub:** [https://github.com/omarek386](https://github.com/omarek386)
- **Website:** [https://omarkhalifa.me](https://omarkhalifa.me)
- **LinkedIn:** [https://linkedin.omarkhalifa.me](https://linkedin.omarkhalifa.me)
- **Email:** [omar@omarkhalifa.me](mailto:omar@omarkhalifa.me)

<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=0:79ADAD,50:396685,100:21384A&height=120&section=footer&text=Omar%20Khalifa%20%E2%80%A2%20simple_ATM_System&fontSize=15&fontColor=FFFFFF&fontAlignY=68" alt="Simple ATM System Footer" width="100%" />
</p>
