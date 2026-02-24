"""株探(Kabutan)からストップ高・ストップ安銘柄を取得するスクレイパー"""

import time
from dataclasses import dataclass
from datetime import date

import requests
from bs4 import BeautifulSoup

# 株探のストップ高・ストップ安一覧ページ
KABUTAN_LIMIT_UP_URL = "https://kabutan.jp/warning/?mode=2_1"
KABUTAN_LIMIT_DOWN_URL = "https://kabutan.jp/warning/?mode=2_2"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "ja,en;q=0.9",
}

REQUEST_TIMEOUT = 15


@dataclass
class LimitStock:
    """ストップ高/ストップ安に達した銘柄の情報"""

    code: str  # 銘柄コード
    name: str  # 銘柄名
    market: str  # 市場区分
    price: str  # 現在値
    change: str  # 前日比
    change_pct: str  # 前日比(%)
    volume: str  # 出来高
    limit_type: str  # "ストップ高" or "ストップ安"


def _parse_stock_table(html: str, limit_type: str) -> list[LimitStock]:
    """株探のテーブルHTMLからストップ高/ストップ安銘柄を抽出する"""
    soup = BeautifulSoup(html, "lxml")
    stocks = []

    table = soup.select_one("table.stock_table")
    if not table:
        return stocks

    rows = table.select("tbody tr")
    for row in rows:
        cells = row.select("td")
        if len(cells) < 6:
            continue

        code_tag = cells[0].select_one("a")
        name_tag = cells[1].select_one("a")
        if not code_tag or not name_tag:
            continue

        code = code_tag.get_text(strip=True)
        name = name_tag.get_text(strip=True)
        market = cells[2].get_text(strip=True) if len(cells) > 2 else ""
        price = cells[3].get_text(strip=True) if len(cells) > 3 else ""
        change = cells[4].get_text(strip=True) if len(cells) > 4 else ""
        change_pct = cells[5].get_text(strip=True) if len(cells) > 5 else ""
        volume = cells[6].get_text(strip=True) if len(cells) > 6 else ""

        stocks.append(
            LimitStock(
                code=code,
                name=name,
                market=market,
                price=price,
                change=change,
                change_pct=change_pct,
                volume=volume,
                limit_type=limit_type,
            )
        )

    return stocks


def fetch_limit_up_stocks() -> list[LimitStock]:
    """ストップ高銘柄を取得する"""
    resp = requests.get(KABUTAN_LIMIT_UP_URL, headers=HEADERS, timeout=REQUEST_TIMEOUT)
    resp.raise_for_status()
    resp.encoding = resp.apparent_encoding
    return _parse_stock_table(resp.text, "ストップ高")


def fetch_limit_down_stocks() -> list[LimitStock]:
    """ストップ安銘柄を取得する"""
    resp = requests.get(
        KABUTAN_LIMIT_DOWN_URL, headers=HEADERS, timeout=REQUEST_TIMEOUT
    )
    resp.raise_for_status()
    resp.encoding = resp.apparent_encoding
    return _parse_stock_table(resp.text, "ストップ安")


def fetch_all_limit_stocks() -> list[LimitStock]:
    """ストップ高・ストップ安の全銘柄を取得する"""
    limit_up = fetch_limit_up_stocks()
    time.sleep(1)  # サーバー負荷軽減のため待機
    limit_down = fetch_limit_down_stocks()
    return limit_up + limit_down
