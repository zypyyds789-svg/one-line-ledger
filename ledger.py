#!/usr/bin/env python3
"""一句话记账：ledger.py "午饭 35" / ledger.py --list [N] / ledger.py --month [YYYY-MM]"""
import json, os, re, sys
from collections import defaultdict
from datetime import date

DATA = os.path.expanduser("~/.one-line-ledger.json")
CATEGORIES = {
    "餐饮": ["饭", "餐", "咖啡", "奶茶", "外卖", "食堂", "早餐", "午餐", "晚餐"],
    "交通": ["打车", "地铁", "公交", "油费", "停车", "高铁", "机票"],
    "购物": ["买", "淘宝", "京东", "衣服", "鞋"],
    "居住": ["房租", "水电", "物业", "宽带"],
    "娱乐": ["电影", "游戏", "会员", "演唱会"],
    "医疗": ["药", "医院", "挂号"],
}

def load():
    if os.path.exists(DATA):
        with open(DATA, encoding="utf-8") as f:
            return json.load(f)
    return []

def save(rows):
    with open(DATA, "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=2)

_AMOUNT_RE = re.compile(
    r"(¥|￥)?\s*(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)\s*(元|块钱|块)?"
)

def _find_amount(text):
    """挑出真正的金额：优先带 ¥/元/块 标记的数字，否则取最后一个数字。

    这样「12月房租 2000」记 2000 而不是 12，「午饭 35元 2人」记 35 而不是 2。
    """
    matches = list(_AMOUNT_RE.finditer(text))
    if not matches:
        return None
    marked = [m for m in matches if m.group(1) or m.group(3)]
    return (marked or matches)[-1]

def parse(text):
    m = _find_amount(text)
    if not m:
        raise ValueError("没找到金额，例如：ledger.py \"午饭 35\"")
    amount = float(m.group(2).replace(",", ""))
    note = re.sub(r"\s+", " ", text[:m.start()] + text[m.end():]).strip(" ，,。")
    category = "其他"
    for cat, words in CATEGORIES.items():
        if any(w in note for w in words):
            category = cat
            break
    return {"date": date.today().isoformat(), "note": note or category,
            "amount": amount, "category": category}

def recent_entries(rows, limit=10):
    """返回最近 limit 笔（新到旧）。limit 必须是正整数。"""
    if not isinstance(limit, int) or isinstance(limit, bool) or limit < 1:
        raise ValueError(f"条数应为正整数，例如 --list 5，收到的是：{limit}")
    return list(reversed(rows[-limit:]))

_MONTH_RE = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")

def monthly_summary(rows, month=None):
    """汇总某个月（默认本月）：返回 (月份, 笔数, 合计, {分类: 合计})。"""
    if month is None:
        month = date.today().strftime("%Y-%m")
    if not _MONTH_RE.match(month):
        raise ValueError(f"月份格式应为 YYYY-MM，例如 2026-12，收到的是：{month}")
    cur = [r for r in rows if r["date"].startswith(month)]
    by_cat = defaultdict(float)
    for r in cur:
        by_cat[r["category"]] += r["amount"]
    return month, len(cur), sum(r["amount"] for r in cur), dict(by_cat)

def main(argv):
    rows = load()
    if argv and argv[0] == "--list":
        if len(argv) > 2:
            print("用法：ledger.py --list [N]", file=sys.stderr)
            return 2
        try:
            limit = int(argv[1]) if len(argv) == 2 else 10
            entries = recent_entries(rows, limit)
        except ValueError:
            print("条数应为正整数，例如：ledger.py --list 5", file=sys.stderr)
            return 2
        if not entries:
            print("还没有记录。")
            return 0
        for r in entries:
            print(f"{r['date']} {r['note']} ¥{r['amount']:.2f}（{r['category']}）")
        return 0
    if argv and argv[0] == "--month":
        if len(argv) > 2:
            print("用法：ledger.py --month [YYYY-MM]", file=sys.stderr)
            return 2
        try:
            month, count, total, by_cat = monthly_summary(
                rows, argv[1] if len(argv) == 2 else None)
        except ValueError as e:
            print(e, file=sys.stderr)
            return 2
        print(f"{month} 共 {count} 笔，合计 ¥{total:.2f}")
        for cat, cat_total in sorted(by_cat.items(), key=lambda x: -x[1]):
            print(f"  {cat}: ¥{cat_total:.2f}")
        return 0
    if not argv:
        print(__doc__)
        return
    row = parse(" ".join(argv))
    rows.append(row)
    save(rows)
    print(f"已记：{row['date']} {row['note']} ¥{row['amount']:.2f}（{row['category']}）")

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
