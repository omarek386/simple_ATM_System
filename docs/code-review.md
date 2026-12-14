# Code Review Notes — `simple_ATM_System`

> **Scope:** Static, line-by-line review of [`ATM_System.py`](../ATM_System.py) (145 lines) as of commit `93ce097`.  
> **Policy:** Documentation-only audit — **no source code was modified**. Hardcoded demo card numbers and PIN values from `ATM_System.py` are intentionally omitted from this document.

---

## Summary Scorecard

| Area | Current State | Key Notes |
| :--- | :--- | :--- |
| **Runtime & Packaging** | Works on Python 3.11+ | Zero third-party dependencies; `from typing import Self` constrains runtime to Python 3.11+. |
| **Core ATM Operations** | Implemented (4 menu options) | Deposit, Withdraw (capped at `100,000`), Show Balance, and Exit operate in memory. |
| **PIN & Auth Handling** | High Risk (Demo Only) | Hardcoded plaintext PINs, visible `input()`, `TypeError` on 3rd wrong PIN, unhandled `ValueError` on non-numeric PIN. |
| **Input Validation & Balance Integrity** | High Risk | Negative deposits/withdrawals and `nan`/`inf` floats are accepted; stale menu `option` re-executes previous action on invalid input. |
| **Maintainability** | Needs Cleanup | Bare `except:` blocks, shadowed identifiers, unused `self` parameter on `print_menu`, and minor prompt typos. |

---

## 1. Strengths

1. **Zero external dependencies:** Uses only Python's standard library (`sys`, `typing`), making it straightforward to clone and run locally with no virtual environment or dependency installation.
2. **Basic separation of model and operations:** Account attributes and accessors live in `cardHolder` (lines 6–44), while transaction handlers (`deposit`, `withdraw`, `check_balance`) and menu rendering (`print_menu`) are separated into module-level functions (lines 47–81).
3. **Import-safe entrypoint:** Interactive execution is wrapped in `if __name__ == "__main__":` (line 83), allowing `ATM_System` to be imported without immediately starting the CLI loop.
4. **Two-step authentication flow:** Requires card lookup before PIN verification and tracks failed PIN attempts with `pinCounter` (lines 95–120).
5. **Withdrawal guardrails:** `withdraw()` validates both a per-transaction ATM ceiling (`withdraw <= 100000`, line 67) and balance sufficiency (`cardHolder.get_balance() >= withdraw`, line 68) before deducting funds.

---

## 2. Security & Validation Risks

### 2.1 PIN Handling & Credential Exposure

- **Hardcoded plaintext credentials (`ATM_System.py` lines 88–92):** Five demo cardholder records embed card numbers and PINs directly in source code in plaintext, with no hashing or salting.
- **Unmasked terminal input (`ATM_System.py` line 112):** PIN entry uses `input("Please enter your PIN : ")`, echoing typed digits visibly on screen instead of masking input with `getpass.getpass()`.
- **Plaintext PIN printing method (`ATM_System.py` lines 39–44):** `cardHolder.print_out()` prints all fields to stdout, including the plaintext PIN on line 41. Although unused in `__main__`, calling it leaks sensitive authentication data.
- **Integer PIN representation (`ATM_System.py` lines 9, 88–92, 112):** Storing and parsing PINs as `int` strips leading zeros (e.g., a leading-zero PIN cannot be faithfully preserved as an integer, and inputs with extra leading zeros match the same integer).
- **Unbounded card-lookup retries (`ATM_System.py` lines 96–106):** Card number enumeration has no retry limit, throttling, or exit option.

### 2.2 Input Validation

- **Unhandled `ValueError` on PIN input (`ATM_System.py` line 112):** `int(input("Please enter your PIN : ").strip())` is not wrapped in a `try`/`except` block. Submitting empty input or any non-numeric character crashes the program with an unhandled `ValueError`.
- **No whitespace trimming on card number (`ATM_System.py` line 98):** Unlike PIN entry, `debitCardNumber = input(...)` does not call `.strip()`, so accidental leading or trailing spaces fail lookup.
- **Bare `except:` clauses swallow control signals (`ATM_System.py` lines 59, 75, 77, 105, 132):** Catching bare `except:` intercepts `BaseException` subclasses including `KeyboardInterrupt` (`Ctrl+C`) and `EOFError` rather than narrowing to `ValueError`.

### 2.3 Balance Logic & Financial Integrity

- **Negative and zero deposits allowed (`ATM_System.py` lines 54–60):** `deposit()` never checks `deposit > 0`. Entering a negative number subtracts from the account balance — bypassing both the withdrawal limit and the insufficient-balance check (and allowing balances to go negative). Entering `0` is accepted as a successful deposit.
- **Negative withdrawals increase balance (`ATM_System.py` lines 62–78):** `withdraw()` never checks `withdraw > 0`. Any negative value satisfies both `withdraw <= 100000` and `balance >= withdraw`, then computes `balance - (-amount)`, **crediting funds to the account during a withdrawal**. Entering `0` is also accepted.
- **Non-finite floats (`nan`, `inf`, `-inf`) corrupt balances (`ATM_System.py` lines 56, 64):** Python's `float()` accepts `"inf"`, `"-inf"`, and `"nan"`.
  - Depositing `inf` or `nan` permanently corrupts the balance (`nan` breaks all future `>=` comparisons).
  - Withdrawing `-inf` passes both `<= 100000` and `balance >= -inf`, setting the balance to `inf`.
  - Withdrawing `nan` evaluates `nan <= 100000` as `False` and prints the misleading ATM-cash-shortage message instead of `"Invalid input"`.
- **Binary floating-point arithmetic (`ATM_System.py` lines 56–57, 64, 69, 88–92):** Balances use binary `float` values rather than `decimal.Decimal` or integer minor units (cents), risking floating-point representation drift and unformatted output (for example, printing 3 decimal places verbatim).
- **Static ATM withdrawal ceiling (`ATM_System.py` line 67):** The `100000` check is a stateless per-transaction constant rather than a tracked ATM cash pool, so repeated withdrawals never reduce the simulated ATM's available cash.

---

## 3. Edge Cases & Bugs

1. **`TypeError` on 3rd failed PIN attempt (`ATM_System.py` lines 3, 117–118):**
   - `exit_program()` is defined with **zero parameters** (`def exit_program():`), but line 118 calls `exit_program(1)` when `pinCounter == 3`.
   - Instead of printing `"Exiting the program..."` and exiting cleanly, the 3rd wrong PIN raises `TypeError: exit_program() takes 0 positional arguments but 1 was given`.
2. **Stale menu `option` re-executes previous operation (`ATM_System.py` lines 127–144):**
   - `option` is initialized once before the loop and only reset to `0` in the `else:` branch (line 144).
   - If a user executes option `1` (Deposit), `2` (Withdraw), or `3` (Show Balance), and on the next prompt enters non-numeric text (e.g., `"abc"`), `int(input())` raises `ValueError`, the `except:` block prints `"Invalid input. Please try again"`, and execution falls straight into `if (option == 1): ...` with the **previous** value of `option`, unexpectedly re-running the prior ATM transaction.
   - When `option` is `0`, non-numeric input triggers **two** error messages in a row: `"Invalid input. Please try again"` (line 133) followed by `"Invalid option. Please try again"` (line 143).
3. **Unnecessary Python 3.11+ coupling via `typing.Self` (`ATM_System.py` lines 2, 47, 129):**
   - `print_menu(self)` is a standalone module-level function with an unused `self` parameter.
   - Line 129 passes `typing.Self` (`print_menu(Self)`) as a dummy argument. Because `typing.Self` was added in Python 3.11 (PEP 673), running the script on Python 3.10 or earlier fails immediately with `ImportError`.
4. **Infinite loop on `EOF` or `Ctrl+C` (`ATM_System.py` lines 96–106, 128–133):**
   - Because bare `except:` is used inside `while True` loops, closing stdin (`EOFError`) or pressing `Ctrl+C` (`KeyboardInterrupt`) during card entry or menu selection does not terminate the program and instead loops continuously printing error messages.
5. **Shadowed names & redundant exception nesting:**
   - Function parameters named `cardHolder` (lines 54, 62, 80) shadow the `cardHolder` class name inside those functions.
   - Local variables `deposit` (line 56) and `withdraw` (line 64) shadow the enclosing function names.
   - `withdraw()` contains a redundant nested `try`/`except` block (lines 66–76 inside lines 63–78).
6. **Unused placeholder object & user-facing typos:**
   - `current_user = cardHolder("", "", "", "", "")` (line 84) is initialized with empty strings and overwritten once a card matches.
   - Prompt strings contain minor spelling/formatting issues: `"Please Enter your choose ...."` (line 48), `"no enough mony in atm please try agin later ...."` (line 74), `"trys!"` (line 120), and `"Welcom "` (line 126).
   - Balances are volatile (in-memory only) and reset on every restart.

---

## 4. Improvement Suggestions

> All items below are **labeled recommendations only** — intentionally not applied so this PR remains documentation-only.

| Label | Priority | Target Location | Recommendation |
| :--- | :---: | :--- | :--- |
| `[Bug Fix]` | High | Lines 3–5, 118 | Fix the signature mismatch between `exit_program()` and `exit_program(1)` (e.g., `def exit_program(code: int = 0) -> None:` passing `code` to `sys.exit(code)`). |
| `[Bug Fix]` | High | Lines 127–144 | Catch `ValueError` specifically on menu input and `continue` immediately on invalid input so stale `option` values can never re-execute a previous operation or emit duplicate errors. |
| `[Validation]` | High | Lines 54–78 | Reject non-positive (`<= 0`) and non-finite (`not math.isfinite(amount)`) amounts in both `deposit()` and `withdraw()`. |
| `[Security]` | High | Lines 88–92, 112 | Move demo/account data out of source code (e.g., external config or database), store salted PIN hashes (`hashlib.pbkdf2_hmac` / `bcrypt` / `argon2`) as strings instead of plaintext integers, use `getpass.getpass()` for masked PIN entry, and remove plaintext PIN output from `print_out()`. |
| `[Validation]` | High | Lines 98, 112 | Wrap PIN parsing in `try`/`except ValueError` (or validate string digits directly with `.isdigit()`) and `.strip()` card number input; add an exit/cancel path and attempt limit for card lookup. |
| `[Data Integrity]` | Medium | Lines 54–81, 88–92 | Replace binary `float` currency math with `decimal.Decimal` (quantized to 2 decimal places) and format balances consistently (e.g., `f"{balance:,.2f}"`). |
| `[Bug Fix]` | Medium | Lines 59, 75, 77, 105, 132 | Replace all bare `except:` clauses with `except ValueError:` (and handle `KeyboardInterrupt`/`EOFError` gracefully at the top level) so the CLI exits cleanly on interrupt or EOF. |
| `[Maintainability]` | Medium | Lines 2, 47, 129 | Remove the unused `self` parameter from `print_menu()` and drop the unused `from typing import Self` import, restoring compatibility with older Python 3 versions. |
| `[Maintainability]` | Low | Lines 6, 54–80 | Follow PEP 8 naming (`CardHolder`, `snake_case` attributes/methods), avoid shadowing class/function names with parameter/local variables, and remove the redundant nested `try`/`except` in `withdraw()`. |
| `[UX]` | Low | Lines 48, 74, 120, 126 | Correct spelling in terminal prompts and optionally track a session-level ATM cash reserve if simulating machine cash availability. |
