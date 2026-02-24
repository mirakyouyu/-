"""Claude APIを使ってストップ高/ストップ安の理由を分析するモジュール"""

import anthropic

from stock_limit_analyzer.scraper import LimitStock

SYSTEM_PROMPT = """\
あなたは日本株の専門アナリストです。
ストップ高・ストップ安になった銘柄について、関連ニュースや市場情報をもとに、
株価が急騰・急落した理由を簡潔に日本語で解説してください。

以下のルールに従ってください:
- 各銘柄について2〜3文で理由を解説すること
- ニュースが提供されている場合はそれを参考にすること
- ニュースがない場合は「詳細な情報が不足しています」と前置きした上で、一般的な可能性を述べること
- 投資助言はしないこと。あくまで事実に基づいた分析のみ行うこと
- 出力は構造化されたテキスト形式で返すこと
"""


def analyze_limit_stocks(
    stocks: list[LimitStock],
    news_map: dict[str, list[dict]],
    max_stocks: int = 10,
) -> str:
    """Claude APIを使ってストップ高/ストップ安銘柄の理由を分析する

    Args:
        stocks: ストップ高/ストップ安銘柄のリスト
        news_map: 各銘柄のニュース {"銘柄コード": [{"title": ..., ...}]}
        max_stocks: 分析する最大銘柄数

    Returns:
        分析レポートのテキスト
    """
    selected = stocks[:max_stocks]

    # Claude APIへ渡すプロンプトを構築
    stock_info_parts = []
    for stock in selected:
        news_list = news_map.get(stock.code, [])
        news_text = "\n".join(
            f"  - [{n['date']}] {n['title']}" for n in news_list
        )
        if not news_text:
            news_text = "  (関連ニュースなし)"

        stock_info_parts.append(
            f"【{stock.code} {stock.name}】\n"
            f"  市場: {stock.market}\n"
            f"  現在値: {stock.price}  前日比: {stock.change} ({stock.change_pct})\n"
            f"  出来高: {stock.volume}\n"
            f"  種別: {stock.limit_type}\n"
            f"  関連ニュース:\n{news_text}"
        )

    stock_info = "\n\n".join(stock_info_parts)

    user_message = (
        f"以下の{len(selected)}銘柄がストップ高またはストップ安になりました。\n"
        "それぞれの銘柄について、急騰・急落の理由を解説してください。\n\n"
        f"{stock_info}"
    )

    client = anthropic.Anthropic()

    # ストリーミングで応答を取得（タイムアウト防止）
    with client.messages.stream(
        model="claude-opus-4-6",
        max_tokens=4096,
        thinking={"type": "adaptive"},
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_message}],
    ) as stream:
        response = stream.get_final_message()

    # テキストブロックを結合して返す
    result_parts = []
    for block in response.content:
        if block.type == "text":
            result_parts.append(block.text)

    return "\n".join(result_parts)
