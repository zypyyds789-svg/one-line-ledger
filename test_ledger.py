#!/usr/bin/env python3
"""ledger.parse 的单元测试：python3 -m unittest test_ledger -v"""
import unittest

from ledger import monthly_summary, parse, recent_entries


class ParseTest(unittest.TestCase):
    def test_simple(self):
        row = parse("午饭 35")
        self.assertEqual(row["amount"], 35.0)
        self.assertEqual(row["note"], "午饭")
        self.assertEqual(row["category"], "餐饮")

    def test_decimal(self):
        self.assertEqual(parse("打车 18.5")["amount"], 18.5)

    def test_number_in_note_is_not_amount(self):
        # 备注里的数字（月份、件数）不能被当成金额
        row = parse("12月房租 2000")
        self.assertEqual(row["amount"], 2000.0)
        self.assertEqual(row["note"], "12月房租")
        self.assertEqual(row["category"], "居住")

        row = parse("买3件衣服 199")
        self.assertEqual(row["amount"], 199.0)
        self.assertEqual(row["note"], "买3件衣服")

    def test_currency_marked_amount_wins(self):
        # 带「元」标记的数字优先于后面的人数等数字
        row = parse("午饭 35元 2人")
        self.assertEqual(row["amount"], 35.0)
        self.assertEqual(row["note"], "午饭 2人")

        self.assertEqual(parse("¥35 午饭")["amount"], 35.0)
        self.assertEqual(parse("咖啡18块")["amount"], 18.0)

    def test_thousands_separator(self):
        row = parse("房租 1,200")
        self.assertEqual(row["amount"], 1200.0)
        self.assertEqual(row["note"], "房租")

    def test_no_amount_raises(self):
        with self.assertRaises(ValueError):
            parse("午饭")


class MonthlySummaryTest(unittest.TestCase):
    ROWS = [
        {"date": "2026-11-03", "note": "午饭", "amount": 35.0, "category": "餐饮"},
        {"date": "2026-11-20", "note": "打车", "amount": 18.5, "category": "交通"},
        {"date": "2026-12-01", "note": "房租", "amount": 1200.0, "category": "居住"},
    ]

    def test_specific_month(self):
        month, count, total, by_cat = monthly_summary(self.ROWS, "2026-11")
        self.assertEqual((month, count, total), ("2026-11", 2, 53.5))
        self.assertEqual(by_cat, {"餐饮": 35.0, "交通": 18.5})

    def test_empty_month(self):
        self.assertEqual(monthly_summary(self.ROWS, "2026-10"),
                         ("2026-10", 0, 0, {}))

    def test_invalid_month_raises(self):
        for bad in ("2026-13", "2026-1", "11", "abcd-ef"):
            with self.assertRaises(ValueError):
                monthly_summary(self.ROWS, bad)


class RecentEntriesTest(unittest.TestCase):
    ROWS = MonthlySummaryTest.ROWS

    def test_newest_first_with_limit(self):
        entries = recent_entries(self.ROWS, 2)
        self.assertEqual([r["note"] for r in entries], ["房租", "打车"])

    def test_limit_larger_than_rows_and_empty(self):
        self.assertEqual(len(recent_entries(self.ROWS, 99)), 3)
        self.assertEqual(recent_entries([], 5), [])

    def test_invalid_limit_raises(self):
        for bad in (0, -1, "5", 1.5, True):
            with self.assertRaises(ValueError):
                recent_entries(self.ROWS, bad)


if __name__ == "__main__":
    unittest.main()
