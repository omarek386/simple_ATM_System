"""Unit and bug-characterization tests for ATM_System.py.

Uses strictly synthetic test fixtures (no hardcoded credentials from ATM_System.py)
and tests ATM_System.py without modifying application code.
"""

import io
import math
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import ATM_System


def make_synthetic_holder(balance: float = 1000.0) -> ATM_System.cardHolder:
    """Create a synthetic cardHolder fixture with no real or repo credentials."""
    return ATM_System.cardHolder(
        cardNum="TEST-CARD-0001",
        pin=1111,
        firstName="Test",
        lastName="User",
        balance=balance,
    )


def run_with_input(func, *args, user_input: str) -> str:
    """Execute a function with mocked stdin and capture stdout."""
    buffer = io.StringIO()
    with patch("builtins.input", return_value=user_input), redirect_stdout(buffer):
        func(*args)
    return buffer.getvalue()


class TestCardHolderModel(unittest.TestCase):
    """Verify cardHolder getters, setters, and console output behavior."""

    def test_initialization_and_getters(self) -> None:
        holder = make_synthetic_holder(balance=250.5)
        self.assertEqual(holder.get_cardNum(), "TEST-CARD-0001")
        self.assertEqual(holder.get_pin(), 1111)
        self.assertEqual(holder.get_firstName(), "Test")
        self.assertEqual(holder.get_lastName(), "User")
        self.assertEqual(holder.get_balance(), 250.5)

    def test_setters_update_all_fields(self) -> None:
        holder = make_synthetic_holder(balance=100.0)
        holder.set_cardNum("TEST-CARD-0002")
        holder.set_pin(2222)
        holder.set_firstName("Alex")
        holder.set_lastName("Example")
        holder.set_balance(425.75)

        self.assertEqual(holder.get_cardNum(), "TEST-CARD-0002")
        self.assertEqual(holder.get_pin(), 2222)
        self.assertEqual(holder.get_firstName(), "Alex")
        self.assertEqual(holder.get_lastName(), "Example")
        self.assertEqual(holder.get_balance(), 425.75)

    def test_print_out_outputs_account_fields(self) -> None:
        holder = make_synthetic_holder(balance=50.0)
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            holder.print_out()
        output = buffer.getvalue()
        self.assertIn("TEST-CARD-0001", output)
        self.assertIn("1111", output)
        self.assertIn("50.0", output)
        self.assertIn("Test", output)
        self.assertIn("User", output)


class TestCheckBalance(unittest.TestCase):
    """Verify check_balance output and immutability."""

    def test_check_balance_prints_balance_without_mutating_state(self) -> None:
        holder = make_synthetic_holder(balance=1234.56)
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            ATM_System.check_balance(holder)
        self.assertIn("Your current balance is :", buffer.getvalue())
        self.assertIn("1234.56", buffer.getvalue())
        self.assertEqual(holder.get_balance(), 1234.56)

    def test_check_balance_zero_value(self) -> None:
        holder = make_synthetic_holder(balance=0.0)
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            ATM_System.check_balance(holder)
        self.assertIn("0.0", buffer.getvalue())


class TestPrintMenuAndExit(unittest.TestCase):
    """Verify print_menu and exit_program behavior as implemented."""

    def test_print_menu_lists_all_four_options(self) -> None:
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            ATM_System.print_menu(None)
        output = buffer.getvalue()
        self.assertIn("1. Deposit", output)
        self.assertIn("2. Withdraw", output)
        self.assertIn("3. Show Balance", output)
        self.assertIn("4. Exit", output)

    def test_print_menu_without_argument_raises_type_error(self) -> None:
        with self.assertRaises(TypeError):
            ATM_System.print_menu()  # type: ignore[call-arg]

    def test_exit_program_prints_message_and_exits_zero(self) -> None:
        buffer = io.StringIO()
        with redirect_stdout(buffer), self.assertRaises(SystemExit) as ctx:
            ATM_System.exit_program()
        self.assertEqual(ctx.exception.code, 0)
        self.assertIn("Exiting the program...", buffer.getvalue())

    def test_exit_program_with_code_argument_currently_raises_type_error(self) -> None:
        """Characterizes the signature mismatch invoked at ATM_System.py:118."""
        with self.assertRaises(TypeError):
            ATM_System.exit_program(1)  # type: ignore[call-arg]


class TestDepositLogic(unittest.TestCase):
    """Verify implemented deposit() logic and input handling."""

    def test_deposit_positive_integer_increases_balance(self) -> None:
        holder = make_synthetic_holder(balance=100.0)
        output = run_with_input(ATM_System.deposit, holder, user_input="250")
        self.assertEqual(holder.get_balance(), 350.0)
        self.assertIn("is successfully", output)
        self.assertIn("350.0", output)

    def test_deposit_positive_decimal_increases_balance(self) -> None:
        holder = make_synthetic_holder(balance=100.25)
        output = run_with_input(ATM_System.deposit, holder, user_input="49.50")
        self.assertAlmostEqual(holder.get_balance(), 149.75)
        self.assertIn("is successfully", output)

    def test_deposit_sequential_transactions_accumulate(self) -> None:
        holder = make_synthetic_holder(balance=0.0)
        run_with_input(ATM_System.deposit, holder, user_input="120.5")
        run_with_input(ATM_System.deposit, holder, user_input="79.5")
        self.assertAlmostEqual(holder.get_balance(), 200.0)

    def test_deposit_non_numeric_input_preserves_balance(self) -> None:
        holder = make_synthetic_holder(balance=500.0)
        output = run_with_input(ATM_System.deposit, holder, user_input="abc")
        self.assertEqual(holder.get_balance(), 500.0)
        self.assertIn("Invalid input", output)

    def test_deposit_empty_input_preserves_balance(self) -> None:
        holder = make_synthetic_holder(balance=500.0)
        output = run_with_input(ATM_System.deposit, holder, user_input="")
        self.assertEqual(holder.get_balance(), 500.0)
        self.assertIn("Invalid input", output)

    def test_deposit_with_non_numeric_balance_caught_as_invalid_input(self) -> None:
        """Characterizes bare except masking TypeError on placeholder balance=''."""
        holder = ATM_System.cardHolder("TEST-CARD-0001", 1111, "Test", "User", "")
        output = run_with_input(ATM_System.deposit, holder, user_input="10")
        self.assertEqual(holder.get_balance(), "")
        self.assertIn("Invalid input", output)


class TestWithdrawLogic(unittest.TestCase):
    """Verify implemented withdraw() logic, boundaries, and input handling."""

    def test_withdraw_valid_amount_decreases_balance(self) -> None:
        holder = make_synthetic_holder(balance=1000.0)
        output = run_with_input(ATM_System.withdraw, holder, user_input="250.5")
        self.assertAlmostEqual(holder.get_balance(), 749.5)
        self.assertIn("is successfully", output)

    def test_withdraw_exact_full_balance_leaves_zero(self) -> None:
        holder = make_synthetic_holder(balance=500.0)
        output = run_with_input(ATM_System.withdraw, holder, user_input="500")
        self.assertEqual(holder.get_balance(), 0.0)
        self.assertIn("is successfully", output)

    def test_withdraw_at_exact_atm_limit_succeeds(self) -> None:
        holder = make_synthetic_holder(balance=150000.0)
        output = run_with_input(ATM_System.withdraw, holder, user_input="100000")
        self.assertEqual(holder.get_balance(), 50000.0)
        self.assertIn("is successfully", output)

    def test_withdraw_just_above_atm_limit_is_rejected(self) -> None:
        holder = make_synthetic_holder(balance=200000.0)
        output = run_with_input(ATM_System.withdraw, holder, user_input="100000.01")
        self.assertEqual(holder.get_balance(), 200000.0)
        self.assertIn("no enough mony in atm", output)

    def test_withdraw_exceeding_balance_within_atm_limit_is_rejected(self) -> None:
        holder = make_synthetic_holder(balance=300.0)
        output = run_with_input(ATM_System.withdraw, holder, user_input="300.01")
        self.assertEqual(holder.get_balance(), 300.0)
        self.assertIn("u dont have enough money", output)

    def test_withdraw_over_both_balance_and_atm_limit_reports_atm_limit_first(self) -> None:
        holder = make_synthetic_holder(balance=500.0)
        output = run_with_input(ATM_System.withdraw, holder, user_input="150000")
        self.assertEqual(holder.get_balance(), 500.0)
        self.assertIn("no enough mony in atm", output)
        self.assertNotIn("u dont have enough money", output)

    def test_withdraw_atm_limit_is_stateless_across_transactions(self) -> None:
        """Characterizes that the 100000 check is per-transaction, not a shared pool."""
        holder = make_synthetic_holder(balance=250000.0)
        run_with_input(ATM_System.withdraw, holder, user_input="100000")
        run_with_input(ATM_System.withdraw, holder, user_input="100000")
        self.assertEqual(holder.get_balance(), 50000.0)

    def test_withdraw_non_numeric_input_preserves_balance(self) -> None:
        holder = make_synthetic_holder(balance=500.0)
        output = run_with_input(ATM_System.withdraw, holder, user_input="not-a-number")
        self.assertEqual(holder.get_balance(), 500.0)
        self.assertIn("Invalid input", output)

    def test_withdraw_empty_input_preserves_balance(self) -> None:
        holder = make_synthetic_holder(balance=500.0)
        output = run_with_input(ATM_System.withdraw, holder, user_input="")
        self.assertEqual(holder.get_balance(), 500.0)
        self.assertIn("Invalid input", output)

    def test_withdraw_zero_on_negative_balance_rejected_as_insufficient_funds(self) -> None:
        holder = make_synthetic_holder(balance=-10.0)
        output = run_with_input(ATM_System.withdraw, holder, user_input="0")
        self.assertEqual(holder.get_balance(), -10.0)
        self.assertIn("u dont have enough money", output)

    def test_deposit_then_withdraw_sequence(self) -> None:
        holder = make_synthetic_holder(balance=100.0)
        run_with_input(ATM_System.deposit, holder, user_input="400")
        run_with_input(ATM_System.withdraw, holder, user_input="150")
        self.assertEqual(holder.get_balance(), 350.0)


class TestDocumentedBugs(unittest.TestCase):
    """Expected-failure tests documenting confirmed bugs without modifying app code.

    Each test encodes the safe/expected behavior and is marked @unittest.expectedFailure
    because ATM_System.py is intentionally unmodified in this review PR.
    """

    @unittest.expectedFailure
    def test_negative_deposit_should_be_rejected(self) -> None:
        holder = make_synthetic_holder(balance=100.0)
        run_with_input(ATM_System.deposit, holder, user_input="-200")
        self.assertEqual(holder.get_balance(), 100.0)

    @unittest.expectedFailure
    def test_zero_deposit_should_be_rejected(self) -> None:
        holder = make_synthetic_holder(balance=100.0)
        output = run_with_input(ATM_System.deposit, holder, user_input="0")
        self.assertNotIn("is successfully", output)

    @unittest.expectedFailure
    def test_negative_withdrawal_should_not_credit_account(self) -> None:
        holder = make_synthetic_holder(balance=100.0)
        run_with_input(ATM_System.withdraw, holder, user_input="-50")
        self.assertEqual(holder.get_balance(), 100.0)

    @unittest.expectedFailure
    def test_zero_withdrawal_should_be_rejected(self) -> None:
        holder = make_synthetic_holder(balance=100.0)
        output = run_with_input(ATM_System.withdraw, holder, user_input="0")
        self.assertNotIn("is successfully", output)

    @unittest.expectedFailure
    def test_nan_deposit_should_not_corrupt_balance(self) -> None:
        holder = make_synthetic_holder(balance=100.0)
        run_with_input(ATM_System.deposit, holder, user_input="nan")
        self.assertTrue(math.isfinite(holder.get_balance()))
        self.assertEqual(holder.get_balance(), 100.0)

    @unittest.expectedFailure
    def test_inf_deposit_should_not_corrupt_balance(self) -> None:
        holder = make_synthetic_holder(balance=100.0)
        run_with_input(ATM_System.deposit, holder, user_input="inf")
        self.assertTrue(math.isfinite(holder.get_balance()))
        self.assertEqual(holder.get_balance(), 100.0)

    @unittest.expectedFailure
    def test_negative_inf_withdrawal_should_not_credit_infinite_balance(self) -> None:
        holder = make_synthetic_holder(balance=100.0)
        run_with_input(ATM_System.withdraw, holder, user_input="-inf")
        self.assertTrue(math.isfinite(holder.get_balance()))
        self.assertEqual(holder.get_balance(), 100.0)

    @unittest.expectedFailure
    def test_nan_withdrawal_should_report_invalid_input(self) -> None:
        holder = make_synthetic_holder(balance=100.0)
        output = run_with_input(ATM_System.withdraw, holder, user_input="nan")
        self.assertIn("Invalid input", output)

    @unittest.expectedFailure
    def test_exit_program_should_accept_exit_code_like_lockout_call(self) -> None:
        with self.assertRaises(SystemExit) as ctx:
            ATM_System.exit_program(1)  # type: ignore[call-arg]
        self.assertEqual(ctx.exception.code, 1)

    @unittest.expectedFailure
    def test_exact_remaining_balance_withdrawal_after_decimal_subtraction(self) -> None:
        """1.0 - 0.9 yields 0.09999999999999998 in binary float, blocking the 0.1 withdrawal."""
        holder = make_synthetic_holder(balance=1.0)
        run_with_input(ATM_System.withdraw, holder, user_input="0.9")
        output = run_with_input(ATM_System.withdraw, holder, user_input="0.1")
        self.assertIn("is successfully", output)
        self.assertAlmostEqual(holder.get_balance(), 0.0)


if __name__ == "__main__":
    unittest.main()
