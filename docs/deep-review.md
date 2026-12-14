# Deep Code Review — `simple_ATM_System`

> **Repository:** `omarek386/simple_ATM_System`  
> **Application Baseline Audited:** `ATM_System.py` (145 lines, unmodified since commit `93ce097`)  
> **Companion Artifacts:** [`docs/code-review.md`](code-review.md) (initial static review from PR #1) · [`tests/test_atm_system.py`](../tests/test_atm_system.py) (automated unit & bug-characterization test suite)  
> **Policy:** Facts-only, read-only audit of application code. **`ATM_System.py` was not modified.** Hardcoded demo card numbers, PINs, and personal/account identifiers from `ATM_System.py` are intentionally omitted throughout this document and the test suite.

---

## 1. File-by-File Inventory

Every tracked file in the repository at the time of inspection:

| File | Lines / Role | Review Summary |
| :--- | :--- | :--- |
| [`ATM_System.py`](../ATM_System.py) | 145 lines — sole application module (`cardHolder` class, 5 module-level functions, and `__main__` interactive CLI entrypoint) | Contains multiple functional, validation, financial-integrity, and error-handling defects detailed in Sections 2–6. |
| [`README.md`](../README.md) | Project documentation (branded in PR #1) | Accurately describes current CLI capabilities and links to review notes and tests. |
| [`docs/code-review.md`](code-review.md) | 100 lines — initial static code review notes (PR #1) | High-level summary of strengths, risks, and suggestions; this document extends it with deeper operational, edge-case, static-analysis, and test-backed evidence. |
| [`tests/test_atm_system.py`](../tests/test_atm_system.py) | Automated `unittest` suite added in this branch | Covers implemented `cardHolder` and transaction behavior with synthetic fixtures plus `@unittest.expectedFailure` bug-reproduction tests. |

---

## 2. Static Analysis Evidence

Commands executed against unmodified [`ATM_System.py`](../ATM_System.py) on Python `3.12.16`:

| Tool / Command | Exit Code | Factual Findings |
| :--- | :---: | :--- |
| `python3 -m py_compile ATM_System.py` | `0` | Valid Python 3.12 syntax. |
| `mypy ATM_System.py` (`mypy 2.4.1`) | `1` | 1 error: `ATM_System.py:118: error: Too many arguments for "exit_program" [call-arg]`. |
| `ruff check ATM_System.py` (`ruff 0.17.5`) | `1` | 7 errors: `I001` unsorted/unformatted imports (`ATM_System.py:1`), `UP039` unnecessary parentheses in `class cardHolder():` (`ATM_System.py:6`), and 5× `E722` bare `except:` clauses (`ATM_System.py:59, 75, 77, 105, 132`). |

---

## 3. Logic Correctness of ATM Operations

### 3.1 Program Exit Helper (`exit_program`, [`ATM_System.py:3-5`](../ATM_System.py#L3-L5))

- Defined with **zero parameters** (`def exit_program():`) and always calls `sys.exit(0)` (success exit status) after printing `"Exiting the program..."`.
- Invoked at [`ATM_System.py:118`](../ATM_System.py#L118) with one positional argument: `exit_program(1)`.
- **Defect:** At runtime, reaching line 118 raises `TypeError: exit_program() takes 0 positional arguments but 1 was given` before `"Exiting the program..."` or `sys.exit(...)` executes. Confirmed by `mypy` and automated test `test_exit_program_with_code_argument_currently_raises_type_error`.

### 3.2 Account Model (`cardHolder`, [`ATM_System.py:6-44`](../ATM_System.py#L6-L44))

- Stores five mutable instance attributes: `cardNum`, `pin`, `firstName`, `lastName`, and `balance` ([`ATM_System.py:7-12`](../ATM_System.py#L7-L12)).
- Provides five getters ([`ATM_System.py:15-24`](../ATM_System.py#L15-L24)) and five setters ([`ATM_System.py:27-36`](../ATM_System.py#L27-L36)) with **no type, range, or invariant checks**:
  - `set_balance` accepts negative numbers, `NaN`, `±inf`, `None`, or strings (`""`) without error.
  - Line 84 constructs a placeholder `cardHolder("", "", "", "", "")` whose `pin` and `balance` are empty strings rather than `int`/`float`. If any operation ever runs on an object with a non-numeric `balance`, arithmetic/comparison raises `TypeError`, which `deposit()` and `withdraw()` catch via bare `except:` and misreport as `"Invalid input"`.
- `print_out()` ([`ATM_System.py:39-44`](../ATM_System.py#L39-L44)) prints every attribute to stdout, including the raw card identifier (line 40) and raw PIN (line 41). While not called in `__main__`, it is a public method on every account object.

### 3.3 Menu Rendering (`print_menu`, [`ATM_System.py:47-52`](../ATM_System.py#L47-L52))

- Defined at module scope (not inside `cardHolder`), yet declares a required unused parameter `self`.
- Calling `print_menu()` with zero arguments raises `TypeError`.
- The `__main__` loop works around this by passing the imported type-system symbol `typing.Self` as a dummy runtime argument (`print_menu(Self)` at [`ATM_System.py:129`](../ATM_System.py#L129)). Because `typing.Self` was introduced in Python 3.11 (PEP 673), importing or running the script on Python ≤ 3.10 fails immediately with `ImportError` at [`ATM_System.py:2`](../ATM_System.py#L2).

### 3.4 Deposit Operation (`deposit`, [`ATM_System.py:54-60`](../ATM_System.py#L54-L60))

- Reads user input via `float(input(...))` ([`ATM_System.py:56`](../ATM_System.py#L56)), adds it unconditionally to `cardHolder.get_balance()`, stores the result via `set_balance()`, and prints confirmation ([`ATM_System.py:57-58`](../ATM_System.py#L57-L58)).
- **Logic defects:**
  1. **No positivity check (`amount > 0`):** Negative amounts are accepted and subtract from the account balance, bypassing both the withdrawal ceiling and the insufficient-funds check, and permitting negative account balances.
  2. **Zero deposit accepted:** `0` and `-0.0` succeed and print a successful-deposit message.
  3. **No finiteness or upper-bound check:** `float()` accepts `"inf"`, `"-inf"`, `"nan"`, and huge exponents such as `"1e309"` (which overflows to `inf`). Depositing `nan` or `inf` permanently corrupts the balance (`nan` causes every subsequent `>=` check in `withdraw()` to evaluate `False`).
  4. **No return value:** Returns `None` on both success and failure, leaving callers unable to detect failed deposits without inspecting stdout or balance deltas.
  5. **Identifier shadowing:** Parameter `cardHolder` (line 54) shadows the `cardHolder` class, and local variable `deposit` (line 56) shadows the `deposit` function.

### 3.5 Withdraw Operation (`withdraw`, [`ATM_System.py:62-78`](../ATM_System.py#L62-L78))

- Reads user input via `float(input(...))` ([`ATM_System.py:64`](../ATM_System.py#L64)), checks `withdraw <= 100000` ([`ATM_System.py:67`](../ATM_System.py#L67)), then checks `cardHolder.get_balance() >= withdraw` ([`ATM_System.py:68`](../ATM_System.py#L68)), and deducts the amount ([`ATM_System.py:69`](../ATM_System.py#L69)).
- **Verified implemented boundaries:**
  - `withdraw == balance` (when `<= 100000`) succeeds and sets balance to `0.0`.
  - `withdraw == 100000` (when `balance >= 100000`) succeeds.
  - `withdraw > 100000` prints `"no enough mony in atm please try agin later ...."` ([`ATM_System.py:74`](../ATM_System.py#L74)) without mutating balance. Because the ATM ceiling is checked *before* `balance >= withdraw`, requesting `150000` from a `500` balance reports an ATM cash shortage rather than insufficient account funds.
  - `balance < withdraw <= 100000` prints `"u dont have enough money"` ([`ATM_System.py:72`](../ATM_System.py#L72)) without mutating balance.
- **Logic defects:**
  1. **Critical — Negative withdrawal increases account balance:** Any negative value `w < 0` satisfies `w <= 100000` and (for any `balance >= w`) satisfies `balance >= w`. Line 69 then evaluates `balance - w = balance + |w|`, **crediting arbitrary funds to the account during a withdrawal**. Passing `"-inf"` sets the balance directly to `inf`.
  2. **Zero withdrawal accepted:** Entering `0` passes both checks whenever `balance >= 0` and prints a successful withdrawal message. Conversely, if the balance was previously made negative (via a negative deposit), withdrawing `0` evaluates `balance >= 0` as `False` and prints `"u dont have enough money"`.
  3. **Misleading `nan` / `+inf` branch:** In IEEE-754 arithmetic, `float("nan") <= 100000` and `float("inf") <= 100000` both evaluate to `False`, so both inputs fall into the `else:` branch (line 74) and print the ATM cash-shortage message instead of `"Invalid input"`.
  4. **Stateless ATM cash ceiling:** The `100000` constant is never decremented across transactions, so repeated `100000` withdrawals in one session never deplete a simulated ATM cash pool.
  5. **Identifier shadowing & redundant `try`:** Parameter `cardHolder` (line 62) and local variable `withdraw` (line 64) shadow the class and function names; lines 66–76 nest a second `try`/`except:` directly inside the outer `try`/`except:` (lines 63–78) with the identical `"Invalid input"` handler.

### 3.6 Balance Inquiry (`check_balance`, [`ATM_System.py:80-81`](../ATM_System.py#L80-L81))

- Calls `print("Your current balance is : ", cardHolder.get_balance())`.
- Prints raw binary `float` values with no currency symbol or fixed decimal places (producing two spaces after `:` due to trailing space in the string literal plus `print()`'s default separator, and emitting raw float noise such as `0.30000000000000004` or 3-decimal demo balances verbatim).
- Unlike `deposit`/`withdraw`, has no error guard if a non-`cardHolder` object is passed.

### 3.7 Main Menu Dispatch Loop ([`ATM_System.py:126-145`](../ATM_System.py#L126-L145))

- Initializes `option = 0` once before the `while True:` loop ([`ATM_System.py:127`](../ATM_System.py#L127)).
- On each iteration: calls `print_menu(Self)`, attempts `option = int(input())` inside `try`/`except:` ([`ATM_System.py:130-133`](../ATM_System.py#L130-L133)), and then **falls through unconditionally** to `if option == 1 ... elif option == 4: break else: ... option = 0` ([`ATM_System.py:134-144`](../ATM_System.py#L134-L144)).
- **Defect 1 — Stale `option` replays prior transaction:** If the user previously chose `1` (Deposit), `2` (Withdraw), or `3` (Show Balance), `option` retains that integer because only the `else:` branch resets `option = 0`. On the next prompt, entering any non-numeric input raises `ValueError` inside `try`, prints `"Invalid input. Please try again"`, and immediately falls through to re-execute the previous `deposit`, `withdraw`, or `check_balance` call.
- **Defect 2 — Duplicate error message when `option == 0`:** On the first prompt (or after an out-of-range integer option), entering non-numeric input prints `"Invalid input. Please try again"` (line 133) **and** falls into `else:` to print `"Invalid option. Please try again"` (line 143).
- **Architectural testability note:** Card lookup, account list initialization, PIN verification, and menu dispatch all live inline under `if __name__ == "__main__":` ([`ATM_System.py:83-145`](../ATM_System.py#L83-L145)) rather than in importable functions, preventing direct unit testing of authentication and menu routing without refactoring or subprocess harnessing.

---

## 4. PIN & Authentication Validation Handling (Generic Analysis)

> No card numbers, PINs, or account names from `ATM_System.py` are reproduced below.

1. **Hardcoded plaintext account records ([`ATM_System.py:87-92`](../ATM_System.py#L87-L92)):** Five demo accounts embed card numbers and integer PINs directly in source code with no hashing, salting, or external configuration/storage.
2. **Unmasked PIN terminal input ([`ATM_System.py:112`](../ATM_System.py#L112)):** Uses built-in `input()` rather than `getpass.getpass()`, echoing typed PIN characters visibly in the terminal.
3. **Plaintext PIN exposure helper ([`ATM_System.py:39-44`](../ATM_System.py#L39-L44)):** `cardHolder.print_out()` prints the stored PIN in plaintext on line 41 if called.
4. **Integer PIN representation & permissive `int()` parsing ([`ATM_System.py:9, 88-92, 112`](../ATM_System.py#L112)):**
   - Representing PINs as `int` prevents preserving leading zeros (a leading-zero PIN cannot be stored faithfully as an integer).
   - `int(input(...).strip())` accepts inputs that are not canonical fixed-length PIN digits, including extra leading zeros, a leading `+` sign, Python numeric underscores (e.g., `1_234`), and non-ASCII Unicode decimal digits.
   - No length validation (e.g., fixed 4-digit or 6-digit format) is enforced.
5. **Unhandled `ValueError` on non-numeric PIN input ([`ATM_System.py:110-120`](../ATM_System.py#L110-L120)):** Unlike card lookup and transaction prompts, line 112 is not wrapped in a `try`/`except ValueError:` block. Submitting empty input, letters, whitespace-only input, or decimal points crashes the process immediately with an unhandled `ValueError` traceback without incrementing `pinCounter` or prompting to retry.
6. **Lockout crash on 3rd failed PIN attempt ([`ATM_System.py:116-118`](../ATM_System.py#L116-L118)):** On the 3rd wrong numeric PIN (`pinCounter == 3`), line 118 calls `exit_program(1)` while `exit_program()` accepts 0 arguments, crashing with `TypeError` instead of executing a controlled exit. Lockout state is also purely per-process and resets upon relaunching the script.
7. **Card lookup validation gaps ([`ATM_System.py:95-106`](../ATM_System.py#L95-L106)):**
   - Card input on line 98 does not call `.strip()`, unlike PIN input on line 112, so accidental leading or trailing whitespace causes lookup failure.
   - Lookup uses `[holder for holder in list_of_cardHolders if holder.cardNum == debitCardNumber]` and selects `debitMatch[0]` (silently picking the first record if duplicate card numbers ever existed).
   - No maximum retry limit, backoff, or user exit/cancel path exists in the card lookup loop, permitting unbounded enumeration.

---

## 5. Balance & Edge-Case Analysis

| Scenario | Input / Initial State | Actual Implemented Behavior (`ATM_System.py`) | Evidence |
| :--- | :--- | :--- | :--- |
| **Negative deposit** | Balance `100.0`, deposit `-150` | Accepted; balance becomes `-50.0` (bypasses withdrawal limit and balance check) | [`ATM_System.py:56-58`](../ATM_System.py#L56-L58) |
| **Zero deposit** | Balance `100.0`, deposit `0` | Accepted; prints success; balance stays `100.0` | [`ATM_System.py:56-58`](../ATM_System.py#L56-L58) |
| **Negative withdrawal** | Balance `100.0`, withdraw `-50` | Passes `<= 100000` and `100.0 >= -50`; sets balance to `150.0` (**credits account**) | [`ATM_System.py:67-70`](../ATM_System.py#L67-L70) |
| **Zero withdrawal (non-negative balance)** | Balance `100.0`, withdraw `0` | Passes both checks; prints success; balance stays `100.0` | [`ATM_System.py:67-70`](../ATM_System.py#L67-L70) |
| **Zero withdrawal (negative balance)** | Balance `-10.0`, withdraw `0` | Fails `balance >= 0`; prints `"u dont have enough money"` | [`ATM_System.py:68-72`](../ATM_System.py#L68-L72) |
| **Exact full-balance withdrawal** | Balance `250.0`, withdraw `250.0` | Succeeds (`>=`); balance becomes `0.0` | [`ATM_System.py:68-70`](../ATM_System.py#L68-L70) |
| **Exact ATM limit withdrawal** | Balance `150000.0`, withdraw `100000` | Succeeds (`<= 100000`); balance becomes `50000.0` | [`ATM_System.py:67-70`](../ATM_System.py#L67-L70) |
| **Just over ATM limit** | Balance `200000.0`, withdraw `100000.01` | Rejected by line 67; prints ATM cash-shortage message; balance unchanged | [`ATM_System.py:67, 73-74`](../ATM_System.py#L67-L74) |
| **Over both balance and ATM limit** | Balance `500.0`, withdraw `150000` | Line 67 runs before line 68; prints ATM cash-shortage message rather than insufficient funds | [`ATM_System.py:67-74`](../ATM_System.py#L67-L74) |
| **Non-finite deposit (`nan` / `inf`)** | Balance `100.0`, deposit `"nan"` or `"inf"` | Accepted by `float()`; balance becomes `nan` or `inf` (corrupting future comparisons) | [`ATM_System.py:56-57`](../ATM_System.py#L56-L57) |
| **Float overflow deposit** | Balance `100.0`, deposit `"1e309"` | `float("1e309")` evaluates to `inf`; balance becomes `inf` | [`ATM_System.py:56-57`](../ATM_System.py#L56-L57) |
| **Non-finite withdrawal (`-inf`)** | Balance `100.0`, withdraw `"-inf"` | Passes `<= 100000` and `100.0 >= -inf`; balance becomes `inf` | [`ATM_System.py:67-70`](../ATM_System.py#L67-L70) |
| **Non-finite withdrawal (`nan` / `inf`)** | Balance `100.0`, withdraw `"nan"` or `"inf"` | `<= 100000` is `False`; prints ATM cash-shortage message instead of `"Invalid input"` | [`ATM_System.py:67, 73-74`](../ATM_System.py#L67-L74) |
| **Binary float precision drift** | Balance `1.0`, withdraw `0.9`, then withdraw `0.1` | `1.0 - 0.9 == 0.09999999999999998 < 0.1`; second withdrawal is **rejected** with `"u dont have enough money"` | [`ATM_System.py:68-72`](../ATM_System.py#L68-L72) |
| **Underscore / scientific notation input** | Deposit `"1_000"` or `"1e2"` | Accepted by `float()` as `1000.0` / `100.0` | [`ATM_System.py:56, 64`](../ATM_System.py#L56-L64) |
| **Corrupted non-numeric balance** | `cardHolder` with `balance=""` (as in line 84) | `deposit()`/`withdraw()` hit `TypeError`, caught by bare `except:`, misreported as `"Invalid input"` | [`ATM_System.py:57-60, 68-78, 84`](../ATM_System.py#L57-L60) |
| **Persistence across runs** | Any balance update | Stored only in RAM (`list_of_cardHolders`); lost upon exit | [`ATM_System.py:87-92`](../ATM_System.py#L87-L92) |

---

## 6. Error Handling Analysis

1. **Five bare `except:` clauses ([`ATM_System.py:59, 75, 77, 105, 132`](../ATM_System.py#L59)):**
   - Bare `except:` catches `BaseException`, including `KeyboardInterrupt` (`Ctrl+C`), `SystemExit`, and `EOFError`, as well as programming bugs (`TypeError`, `AttributeError`, `NameError`).
   - Inside infinite `while True:` loops (card lookup at lines 96–106 and menu selection at lines 128–133), closing stdin (`EOFError`) or pressing `Ctrl+C` (`KeyboardInterrupt`) does not terminate the program — instead it loops continuously printing error messages.
   - Inside `deposit()` (line 59) and `withdraw()` (lines 75, 77), any `TypeError` or `AttributeError` on the account object is masked behind `"Invalid input"`.
2. **Redundant nested `try`/`except:` in `withdraw()` ([`ATM_System.py:63-78`](../ATM_System.py#L63-L78)):**
   - The inner `try`/`except:` (lines 66–76) prints the exact same `"Invalid input"` message as the outer `try`/`except:` (lines 63–78), adding indentation without adding distinct error handling.
3. **Missing `try`/`except ValueError` on PIN entry ([`ATM_System.py:112`](../ATM_System.py#L112)):**
   - The one interactive `int(input(...))` call that lacks exception handling is PIN entry, making any non-numeric input a fatal crash.
4. **Inconsistent exit handling:**
   - Lockout path calls `exit_program(1)` (crashes with `TypeError`), while normal exit uses `break` (exits with status `0` after printing `"Thank you......."`).

---

## 7. Prioritized Fixes (Labeled Suggestions Only)

> **Note:** Every item below is a **labeled suggestion** for future work. No changes were applied to [`ATM_System.py`](../ATM_System.py) in this PR.

| Priority | Labels | Evidence Location | Suggested Fix |
| :---: | :--- | :--- | :--- |
| **P0** | `[Suggestion]` `[Bug Fix]` | [`ATM_System.py:3-5, 118`](../ATM_System.py#L118) | Update `exit_program` to accept an optional exit code (`def exit_program(code: int = 0) -> None:`) and pass `code` to `sys.exit(code)`, fixing the `TypeError` on the 3rd failed PIN attempt. |
| **P0** | `[Suggestion]` `[Validation]` `[Bug Fix]` | [`ATM_System.py:54-78`](../ATM_System.py#L54-L78) | Reject amounts that are non-positive (`amount <= 0`) or non-finite (`not math.isfinite(amount)`) in both `deposit()` and `withdraw()` so negative withdrawals cannot credit funds, negative deposits cannot bypass withdrawal checks, and `nan`/`inf` cannot corrupt balances. |
| **P0** | `[Suggestion]` `[Bug Fix]` | [`ATM_System.py:127-144`](../ATM_System.py#L127-L144) | Catch `ValueError` specifically on menu input and `continue` immediately on invalid input (or reset `option = None` at the start of every loop iteration) so invalid menu input cannot replay the prior transaction or print duplicate error messages. |
| **P1** | `[Suggestion]` `[Security]` | [`ATM_System.py:39-44, 88-92, 112`](../ATM_System.py#L88-L92) | Remove hardcoded plaintext demo credentials from source code (load from external config/store or seed via environment/fixtures), store salted password/PIN hashes (`hashlib.pbkdf2_hmac` / `argon2` / `bcrypt`) using string PINs (preserving leading zeros), compare digests with `hmac.compare_digest`, mask terminal input with `getpass.getpass()`, and remove plaintext PIN printing from `print_out()`. |
| **P1** | `[Suggestion]` `[Validation]` `[Error Handling]` | [`ATM_System.py:96-120`](../ATM_System.py#L96-L120) | Validate PIN input as strict ASCII digits (or wrap parsing in `try`/`except ValueError:`), `.strip()` card number input, enforce a card-lookup retry limit and cancel/exit option, and handle `KeyboardInterrupt`/`EOFError` cleanly at the top level. |
| **P1** | `[Suggestion]` `[Error Handling]` | [`ATM_System.py:59, 75, 77, 105, 132`](../ATM_System.py#L59) | Replace all 5 bare `except:` clauses with specific exception types (`except ValueError:`) and remove the redundant inner `try`/`except` in `withdraw()`. |
| **P2** | `[Suggestion]` `[Data Integrity]` | [`ATM_System.py:54-81, 88-92`](../ATM_System.py#L54-L81) | Replace binary `float` arithmetic with `decimal.Decimal` (quantized to 2 decimal places with explicit rounding) or integer minor units (cents), preventing drift like `1.0 - 0.9 < 0.1`, and format currency output consistently (e.g., `f"{balance:,.2f}"`). |
| **P2** | `[Suggestion]` `[Architecture]` `[Testability]` | [`ATM_System.py:47-145`](../ATM_System.py#L47-L145) | Separate pure domain logic (deposit/withdraw/validate/authenticate functions taking explicit arguments and returning typed results or raising domain exceptions) from CLI I/O (`input`/`print`) so all business rules and auth flows can be unit-tested directly without mocking stdin/stdout. |
| **P2** | `[Suggestion]` `[Compatibility]` | [`ATM_System.py:2, 47, 129`](../ATM_System.py#L2) | Remove the unused `self` parameter from `print_menu()` and delete the unused `from typing import Self` import, restoring compatibility with Python `< 3.11`. |
| **P3** | `[Suggestion]` `[Maintainability]` `[UX]` | [`ATM_System.py:6, 48, 54-80, 84, 120, 126`](../ATM_System.py#L6) | Follow PEP 8 naming (`CardHolder`, `snake_case` fields/methods), remove empty class parentheses (`class CardHolder:`), avoid shadowing class/function names with parameters/locals, drop the unused placeholder `cardHolder("", "", "", "", "")`, validate inputs in setters/constructor, track an optional session ATM cash pool, and fix prompt typos (`"Welcom "`, `"trys!"`, `"Please Enter your choose ...."`, `"no enough mony..."`). |
