"""各銘柄に関連するニュースを取得するモジュール"""

import time

import requests
from bs4 import BeautifulSoup

from stock_limit_analyzer.scraper import HEADERS, REQUEST_TIMEOUT, LimitStock

# 株探の個別銘柄ニュースページ
KABUTAN_NEWS_URL = "https://kabutan.jp/stock/news?code={code}"


def fetch_stock_news(code: str, max_articles: int = 5) -> list[dict]:
    """指定された銘柄コードの最新ニュースを取得する

    Returns:
        [{"title": "...", "date": "...", "source": "..."}, ...]
    """
    url = KABUTAN_NEWS_URL.format(code=code)
    try:
        resp = requests.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        resp.encoding = resp.apparent_encoding
    except requests.RequestException:
        return []

    soup = BeautifulSoup(resp.text, "lxml")
    articles = []

    # 株探のニュース一覧テーブルを解析
    news_trs = soup.select("div.news_contents tr")
    for tr in news_trs[:max_articles]:
        cells = tr.select("td")
        if len(cells) < 2:
            continue

        date_text = cells[0].get_text(strip=True)
        title_tag = cells[1].select_one("a")
        title = title_tag.get_text(strip=True) if title_tag else cells[1].get_text(strip=True)

        articles.append({
            "title": title,
            "date": date_text,
            "source": "株探",
        })

    return articles


def fetch_news_for_stocks(
    stocks: list[LimitStock], max_articles_per_stock: int = 3, delay: float = 0.5
) -> dict[str, list[dict]]:
    """複数銘柄のニュースをまとめて取得する

    Returns:
        {"銘柄コード": [{"title": ..., "date": ..., "source": ...}, ...], ...}
    """
    news_map: dict[str, list[dict]] = {}

    for stock in stocks:
        news = fetch_stock_news(stock.code, max_articles=max_articles_per_stock)
        news_map[stock.code] = news
        time.sleep(delay)  # サーバー負荷軽減

    return news_map
