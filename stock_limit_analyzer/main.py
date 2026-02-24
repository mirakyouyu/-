"""ストップ高・ストップ安分析システム メインエントリーポイント

使い方:
    # 基本実行 (ストップ高5 + ストップ安5 = 計10銘柄を分析)
    python -m stock_limit_analyzer.main

    # 分析銘柄数を指定
    python -m stock_limit_analyzer.main --count 5

    # レポートをファイルに保存
    python -m stock_limit_analyzer.main --output report.txt

    # ストップ高のみ / ストップ安のみ
    python -m stock_limit_analyzer.main --type up
    python -m stock_limit_analyzer.main --type down

環境変数:
    ANTHROPIC_API_KEY: Claude APIキー (必須)
"""

import argparse
import os
import sys
from datetime import date

from stock_limit_analyzer.analyzer import analyze_limit_stocks
from stock_limit_analyzer.news import fetch_news_for_stocks
from stock_limit_analyzer.report import generate_report
from stock_limit_analyzer.scraper import (
    LimitStock,
    fetch_limit_down_stocks,
    fetch_limit_up_stocks,
)


def select_stocks(
    limit_up: list[LimitStock],
    limit_down: list[LimitStock],
    stock_type: str,
    count: int,
) -> list[LimitStock]:
    """分析対象の銘柄を選択する

    ストップ高とストップ安からバランスよく選択する。
    """
    if stock_type == "up":
        return limit_up[:count]
    elif stock_type == "down":
        return limit_down[:count]
    else:
        # バランスよく選択 (ストップ高/ストップ安を半分ずつ)
        half = count // 2
        remainder = count % 2
        selected_up = limit_up[: half + remainder]
        selected_down = limit_down[:half]
        return selected_up + selected_down


def main():
    parser = argparse.ArgumentParser(
        description="日本株ストップ高・ストップ安分析レポートを生成します"
    )
    parser.add_argument(
        "--count",
        type=int,
        default=10,
        help="分析する銘柄数 (デフォルト: 10)",
    )
    parser.add_argument(
        "--type",
        choices=["all", "up", "down"],
        default="all",
        help="分析対象 (all=両方, up=ストップ高のみ, down=ストップ安のみ)",
    )
    parser.add_argument(
        "--output",
        type=str,
        default=None,
        help="レポート出力先ファイルパス (省略時は標準出力)",
    )
    parser.add_argument(
        "--no-analysis",
        action="store_true",
        help="Claude APIによる分析をスキップ (銘柄一覧のみ)",
    )
    args = parser.parse_args()

    # APIキーの確認
    if not args.no_analysis and not os.environ.get("ANTHROPIC_API_KEY"):
        print(
            "エラー: ANTHROPIC_API_KEY 環境変数が設定されていません。",
            file=sys.stderr,
        )
        print(
            "  export ANTHROPIC_API_KEY='your-api-key'",
            file=sys.stderr,
        )
        sys.exit(1)

    # 1. ストップ高・ストップ安銘柄を取得
    print("ストップ高・ストップ安銘柄を取得中...", file=sys.stderr)

    limit_up = []
    limit_down = []
    if args.type in ("all", "up"):
        limit_up = fetch_limit_up_stocks()
        print(f"  ストップ高: {len(limit_up)}銘柄", file=sys.stderr)
    if args.type in ("all", "down"):
        limit_down = fetch_limit_down_stocks()
        print(f"  ストップ安: {len(limit_down)}銘柄", file=sys.stderr)

    all_stocks = limit_up + limit_down
    if not all_stocks:
        print("本日はストップ高・ストップ安の銘柄がありませんでした。", file=sys.stderr)
        sys.exit(0)

    # 2. 分析対象を選択
    selected = select_stocks(limit_up, limit_down, args.type, args.count)
    print(f"分析対象: {len(selected)}銘柄を選択", file=sys.stderr)

    # 3. ニュースを取得
    print("関連ニュースを取得中...", file=sys.stderr)
    news_map = fetch_news_for_stocks(selected)

    # 4. Claude APIで分析
    if args.no_analysis:
        analysis = "(分析スキップ)"
    else:
        print("Claude APIで分析中...", file=sys.stderr)
        analysis = analyze_limit_stocks(selected, news_map, max_stocks=args.count)

    # 5. レポート生成
    report = generate_report(all_stocks, analysis)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(report)
        print(f"レポートを {args.output} に保存しました。", file=sys.stderr)
    else:
        print(report)


if __name__ == "__main__":
    main()
