#!/usr/bin/env python3
"""一句话记账：ledger.py "午饭 35" / ledger.py --month"""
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

def main(argv):
    rows = load()
    if argv and argv[0] == "--month":
        month = date.today().strftime("%Y-%m")
        cur = [r for r in rows if r["date"].startswith(month)]
        by_cat = defaultdict(float)
        for r in cur:
            by_cat[r["category"]] += r["amount"]
        print(f"{month} 共 {len(cur)} 笔，合计 ¥{sum(r['amount'] for r in cur):.2f}")
        for cat, total in sorted(by_cat.items(), key=lambda x: -x[1]):
            print(f"  {cat}: ¥{total:.2f}")
        return
    if not argv:
        print(__doc__)
        return
    row = parse(" ".join(argv))
    rows.append(row)
    save(rows)
    print(f"已记：{row['date']} {row['note']} ¥{row['amount']:.2f}（{row['category']}）")

if __name__ == "__main__":
    main(sys.argv[1:])
