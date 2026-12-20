# one-line-ledger 一句话记账

用一句话记一笔账，自动分类、按月统计。零依赖，Python 3 即可。

## 用法

```bash
python3 ledger.py "午饭 35"
python3 ledger.py "打车 18.5"
python3 ledger.py --month
```

数据保存在 `~/.one-line-ledger.json`，纯本地，不上传。

## 分类

餐饮 / 交通 / 购物 / 居住 / 娱乐 / 医疗 / 其他，按关键词自动匹配，可在 `ledger.py` 的 `CATEGORIES` 里增删。

## License

MIT
