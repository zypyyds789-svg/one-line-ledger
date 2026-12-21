#!/usr/bin/env python3
"""ledger.parse 的单元测试：python3 -m unittest test_ledger -v"""
import unittest

from ledger import parse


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


if __name__ == "__main__":
    unittest.main()
