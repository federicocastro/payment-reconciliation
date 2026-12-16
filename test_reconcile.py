"""`python3 -m unittest`: tests for reconcile.py. Standard library only."""

import unittest

from reconcile import find_unsettled, merchant_fee_cents


def row(payment_id, amount_cents):
    return {"payment_id": payment_id, "amount_cents": amount_cents}


class FindUnsettledTest(unittest.TestCase):
    def test_one_line_settles_every_repeat_of_a_payment(self):
        payments = [row("a", 1000), row("b", 500), row("a", 1000)]
        self.assertEqual(find_unsettled(payments, [row("a", 1000)]), ["b"])

    def test_repeated_id_with_another_amount_is_unsettled(self):
        payments = [row("a", 1000), row("a", 900)]
        self.assertEqual(find_unsettled(payments, [row("a", 1000)]), ["a"])

    def test_repeated_payment_without_a_line_is_listed_each_time(self):
        payments = [row("a", 1000), row("a", 1000)]
        self.assertEqual(find_unsettled(payments, []), ["a", "a"])

    def test_matching_line_wins_over_mismatched_line_in_any_order(self):
        wrong, right = row("a", 900), row("a", 1000)
        for settlements in ([wrong, right], [right, wrong]):
            with self.subTest(settlements=settlements):
                self.assertEqual(find_unsettled([row("a", 1000)], settlements), [])

    def test_lines_with_the_same_id_are_not_added_together(self):
        settlements = [row("a", 600), row("a", 400)]
        self.assertEqual(find_unsettled([row("a", 1000)], settlements), ["a"])

    def test_same_amount_with_another_id_is_unsettled(self):
        self.assertEqual(find_unsettled([row("a", 1000)], [row("b", 1000)]), ["a"])


class MerchantFeeCentsTest(unittest.TestCase):
    def check(self, cases):
        for amount_cents, rate_percent, fee in cases:
            with self.subTest(amount_cents=amount_cents, rate_percent=rate_percent):
                self.assertEqual(merchant_fee_cents(amount_cents, rate_percent), fee)

    def test_half_a_cent_goes_up(self):
        # exact fees: 0.5, 1.5, 2.5, 4.5
        self.check([(50, "1", 1), (150, "1", 2), (250, "1", 3), (450, "1", 5)])

    def test_just_below_and_above_half_a_cent(self):
        # exact fees: 0.49, 2.49, 2.51
        self.check([(49, "1", 0), (249, "1", 2), (251, "1", 3)])

    def test_half_a_cent_with_decimal_rates_is_exact(self):
        # exact fees: 34.5, 38.5, 14.5
        self.check([(3000, "1.15", 35), (5500, "0.7", 39), (500, "2.9", 15)])

    def test_zero_and_full_rate(self):
        self.check([(0, "2.9", 0), (1000, "0", 0), (1000, "100", 1000)])

    def test_fee_is_an_int(self):
        self.assertIs(type(merchant_fee_cents(1000, "2.9")), int)


if __name__ == "__main__":
    unittest.main()
