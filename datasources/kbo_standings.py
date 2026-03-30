"""KBO 순위표 스크래퍼

데이터 소스: https://www.koreabaseball.com/Record/TeamRank/TeamRankDaily.aspx
- 10개 팀 순위, 승/패/무, 승률, 게임차, 연속, 홈/원정 기록
- 정적 HTML (requests + BeautifulSoup으로 파싱 가능)
"""
import re
from dataclasses import dataclass

import requests
from bs4 import BeautifulSoup
from loguru import logger

STANDINGS_URL = "https://www.koreabaseball.com/Record/TeamRank/TeamRankDaily.aspx"


@dataclass
class TeamStanding:
    rank: int
    team: str
    games: int
    wins: int
    losses: int
    draws: int
    win_rate: str
    games_behind: str
    last_10: str
    streak: str
    home_record: str
    away_record: str


def fetch_standings() -> list[TeamStanding]:
    """KBO 팀 순위표를 가져온다."""
    logger.info("Fetching KBO standings")

    try:
        resp = requests.get(
            STANDINGS_URL,
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=15,
        )
        resp.raise_for_status()
    except requests.RequestException as e:
        logger.error(f"KBO standings request failed: {e}")
        return []

    soup = BeautifulSoup(resp.text, "lxml")
    tbody = soup.select_one("tbody")
    if not tbody:
        logger.warning("No tbody found in standings page")
        return []

    standings = []
    for row in tbody.select("tr"):
        cells = [td.get_text(strip=True) for td in row.select("td")]
        if len(cells) < 12:
            continue

        try:
            standings.append(TeamStanding(
                rank=int(cells[0]),
                team=cells[1],
                games=int(cells[2]),
                wins=int(cells[3]),
                losses=int(cells[4]),
                draws=int(cells[5]),
                win_rate=cells[6],
                games_behind=cells[7],
                last_10=cells[8],
                streak=cells[9],
                home_record=cells[10],
                away_record=cells[11],
            ))
        except (ValueError, IndexError) as e:
            logger.warning(f"Failed to parse standings row: {cells} - {e}")
            continue

    logger.info(f"Fetched standings for {len(standings)} teams")
    return standings
