"""KBO 시즌 리더 (타자/투수) 스크래퍼

데이터 소스:
- 타자: https://www.koreabaseball.com/Record/Player/HitterBasic/Basic1.aspx
- 투수: https://www.koreabaseball.com/Record/Player/PitcherBasic/Basic1.aspx
- 정적 HTML 테이블로 제공, requests + BeautifulSoup 파싱
"""
from dataclasses import dataclass

import requests
from bs4 import BeautifulSoup
from loguru import logger

KBO_BASE = "https://www.koreabaseball.com"
HITTER_URL = f"{KBO_BASE}/Record/Player/HitterBasic/Basic1.aspx"
PITCHER_URL = f"{KBO_BASE}/Record/Player/PitcherBasic/Basic1.aspx"


@dataclass
class HitterLeader:
    """순위/선수명/팀명/AVG/G/PA/AB/R/H/2B/3B/HR/TB/RBI/SAC/SF"""
    rank: int
    name: str
    team: str
    avg: str
    games: int
    pa: int
    ab: int
    runs: int
    hits: int
    doubles: int = 0
    triples: int = 0
    hr: int = 0
    tb: int = 0
    rbi: int = 0


@dataclass
class PitcherLeader:
    """순위/선수명/팀명/ERA/G/W/L/SV/HLD/WPCT/IP/H/HR/BB/HBP/SO/R/ER/WHIP"""
    rank: int
    name: str
    team: str
    era: str
    games: int
    wins: int
    losses: int
    saves: int
    holds: int = 0
    innings: str = ""
    hits_allowed: int = 0
    hr_allowed: int = 0
    bb: int = 0
    strikeouts: int = 0


def _parse_int(val: str) -> int:
    try:
        return int(val)
    except (ValueError, TypeError):
        return 0


def fetch_hitter_leaders(top_n: int = 10) -> list[HitterLeader]:
    """시즌 타율 상위 타자를 가져온다."""
    logger.info("Fetching KBO hitter leaders")

    try:
        resp = requests.get(HITTER_URL, headers={"User-Agent": "Mozilla/5.0"}, timeout=15)
        resp.raise_for_status()
    except requests.RequestException as e:
        logger.error(f"KBO hitter leaders request failed: {e}")
        return []

    soup = BeautifulSoup(resp.text, "lxml")
    tbody = soup.select_one("tbody")
    if not tbody:
        return []

    leaders = []
    for row in tbody.select("tr"):
        cells = [td.get_text(strip=True) for td in row.select("td")]
        if len(cells) < 8:
            continue
        try:
            leaders.append(HitterLeader(
                rank=_parse_int(cells[0]),
                name=cells[1],
                team=cells[2],
                avg=cells[3],
                games=_parse_int(cells[4]),
                pa=_parse_int(cells[5]),
                ab=_parse_int(cells[6]),
                runs=_parse_int(cells[7]),
                hits=_parse_int(cells[8]),
                doubles=_parse_int(cells[9]) if len(cells) > 9 else 0,
                triples=_parse_int(cells[10]) if len(cells) > 10 else 0,
                hr=_parse_int(cells[11]) if len(cells) > 11 else 0,
                tb=_parse_int(cells[12]) if len(cells) > 12 else 0,
                rbi=_parse_int(cells[13]) if len(cells) > 13 else 0,
            ))
        except (ValueError, IndexError):
            continue

    logger.info(f"Fetched {len(leaders)} hitter leaders")
    return leaders[:top_n]


def fetch_pitcher_leaders(top_n: int = 10) -> list[PitcherLeader]:
    """시즌 방어율 상위 투수를 가져온다."""
    logger.info("Fetching KBO pitcher leaders")

    try:
        resp = requests.get(PITCHER_URL, headers={"User-Agent": "Mozilla/5.0"}, timeout=15)
        resp.raise_for_status()
    except requests.RequestException as e:
        logger.error(f"KBO pitcher leaders request failed: {e}")
        return []

    soup = BeautifulSoup(resp.text, "lxml")
    tbody = soup.select_one("tbody")
    if not tbody:
        return []

    leaders = []
    for row in tbody.select("tr"):
        cells = [td.get_text(strip=True) for td in row.select("td")]
        if len(cells) < 8:
            continue
        try:
            leaders.append(PitcherLeader(
                rank=_parse_int(cells[0]),
                name=cells[1],
                team=cells[2],
                era=cells[3],
                games=_parse_int(cells[4]),
                wins=_parse_int(cells[5]),
                losses=_parse_int(cells[6]),
                saves=_parse_int(cells[7]),
                holds=_parse_int(cells[8]) if len(cells) > 8 else 0,
                innings=cells[10] if len(cells) > 10 else "",
                hits_allowed=_parse_int(cells[11]) if len(cells) > 11 else 0,
                hr_allowed=_parse_int(cells[12]) if len(cells) > 12 else 0,
                bb=_parse_int(cells[13]) if len(cells) > 13 else 0,
                strikeouts=_parse_int(cells[15]) if len(cells) > 15 else 0,
            ))
        except (ValueError, IndexError):
            continue

    logger.info(f"Fetched {len(leaders)} pitcher leaders")
    return leaders[:top_n]
