"""レポート生成モジュール"""

from datetime import date

from stock_limit_analyzer.scraper import LimitStock


def format_stock_summary(stocks: list[LimitStock], limit_type: str) -> str:
    """指定タイプの銘柄一覧をフォーマットする"""
    filtered = [s for s in stocks if s.limit_type == limit_type]
    if not filtered:
        return f"  {limit_type}の銘柄はありませんでした。\n"

    lines = []
    for i, s in enumerate(filtered, 1):
        lines.append(
            f"  {i}. [{s.code}] {s.name} ({s.market})"
            f"  {s.price}円  {s.change} ({s.change_pct})  出来高: {s.volume}"
        )
    return "\n".join(lines)


def generate_report(
    stocks: list[LimitStock],
    analysis: str,
    report_date: date | None = None,
) -> str:
    """最終レポートを生成する"""
    if report_date is None:
        report_date = date.today()

    limit_up = [s for s in stocks if s.limit_type == "ストップ高"]
    limit_down = [s for s in stocks if s.limit_type == "ストップ安"]

    report = (
        f"{'=' * 60}\n"
        f"  日本株 ストップ高・ストップ安 デイリーレポート\n"
        f"  {report_date.strftime('%Y年%m月%d日')}\n"
        f"{'=' * 60}\n"
        f"\n"
        f"■ 概要\n"
        f"  ストップ高: {len(limit_up)}銘柄\n"
        f"  ストップ安: {len(limit_down)}銘柄\n"
        f"\n"
        f"{'─' * 60}\n"
        f"■ ストップ高銘柄\n"
        f"{'─' * 60}\n"
        f"{format_stock_summary(stocks, 'ストップ高')}\n"
        f"\n"
        f"{'─' * 60}\n"
        f"■ ストップ安銘柄\n"
        f"{'─' * 60}\n"
        f"{format_stock_summary(stocks, 'ストップ安')}\n"
        f"\n"
        f"{'─' * 60}\n"
        f"■ AI分析 (Claude による理由解説)\n"
        f"{'─' * 60}\n"
        f"{analysis}\n"
        f"\n"
        f"{'=' * 60}\n"
        f"※ 本レポートは情報提供を目的としたものであり、投資助言ではありません。\n"
        f"  投資判断はご自身の責任で行ってください。\n"
        f"{'=' * 60}\n"
    )

    return report
