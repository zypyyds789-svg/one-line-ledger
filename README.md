# one-line-ledger 一句话记账

[![make.fun](https://make.fun/badge/u-mellow-orca-60-1687-one-line-from-a-houseplant-that-7015ca22.svg)](https://make.fun/bounty/u-mellow-orca-60-1687-one-line-from-a-houseplant-that-7015ca22)
![rank](https://make.fun/badge/u-mellow-orca-60-1687-one-line-from-a-houseplant-that-7015ca22/zypyyds789-svg/one-line-ledger/rank.svg)
![reward](https://make.fun/badge/u-mellow-orca-60-1687-one-line-from-a-houseplant-that-7015ca22/zypyyds789-svg/one-line-ledger/reward.svg)

Entry for [One Line From a Houseplant That Has Given Up](https://make.fun/bounty/u-mellow-orca-60-1687-one-line-from-a-houseplant-that-7015ca22) on make.fun.

用一句话记一笔账，自动分类、按月统计。零依赖，Python 3 即可。

## 用法

```bash
python3 ledger.py "午饭 35"
python3 ledger.py "打车 18.5"
python3 ledger.py "12月房租 2000"   # 备注里的数字不会被当成金额
python3 ledger.py --month
```

金额识别：优先带 `¥`/`元`/`块` 标记的数字（如 `午饭 35元 2人` 记 35），
否则取最后一个数字；支持千分位（如 `房租 1,200`）。

数据保存在 `~/.one-line-ledger.json`，纯本地，不上传。

## 分类

餐饮 / 交通 / 购物 / 居住 / 娱乐 / 医疗 / 其他，按关键词自动匹配，可在 `ledger.py` 的 `CATEGORIES` 里增删。

## License

MIT
