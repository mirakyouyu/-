# 日本株 ストップ高・ストップ安 分析システム

毎朝の株価ストップ高/ストップ安銘柄を自動取得し、Claude APIで急騰・急落の理由を分析するツール。

## セットアップ

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY='your-api-key'
```

## 使い方

```bash
# 基本実行 (ストップ高/ストップ安から計10銘柄を分析)
python -m stock_limit_analyzer.main

# 分析銘柄数を変更
python -m stock_limit_analyzer.main --count 5

# ストップ高のみ / ストップ安のみ
python -m stock_limit_analyzer.main --type up
python -m stock_limit_analyzer.main --type down

# レポートをファイルに保存
python -m stock_limit_analyzer.main --output report.txt

# Claude分析なしで銘柄一覧のみ取得
python -m stock_limit_analyzer.main --no-analysis
```

## 毎朝の自動実行 (cron)

```bash
# 平日9:30に実行 (東証の前場開始後)
30 9 * * 1-5 cd /path/to/project && python -m stock_limit_analyzer.main --output /path/to/reports/$(date +\%Y\%m\%d).txt
```

## 構成

```
stock_limit_analyzer/
├── __init__.py
├── main.py        # エントリーポイント (CLI)
├── scraper.py     # 株探からストップ高/ストップ安データを取得
├── news.py        # 各銘柄の関連ニュースを取得
├── analyzer.py    # Claude APIで理由を分析
└── report.py      # レポート生成
```

## データソース

- 銘柄データ: [株探 (Kabutan)](https://kabutan.jp/)
- ニュース: 株探の個別銘柄ニュース
- 分析: Claude API (Anthropic)
