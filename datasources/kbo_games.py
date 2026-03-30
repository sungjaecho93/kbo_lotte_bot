"""KBO 공식 사이트에서 경기 결과를 가져오는 모듈

데이터 소스: https://www.koreabaseball.com/ws/Main.asmx/GetKboGameList
- 일자별 전체 경기 목록 (스코어, 선발/승리/패전/세이브 투수, 구장 등)
- 인증 불필요, POST JSON 요청
"""
import json
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta

import requests
from loguru import logger

KBO_BASE = "https://www.koreabaseball.com"
GAME_LIST_URL = f"{KBO_BASE}/ws/Main.asmx/GetKboGameList"

TEAM_CODE_TO_NAME = {
    "HT": "KIA", "OB": "두산", "SS": "삼성", "LG": "LG",
    "SK": "SSG", "SG": "SSG", "LT": "롯데", "HH": "한화",
    "NC": "NC", "KT": "KT", "WO": "키움",
}

TEAM_NAME_TO_CODE = {v: k for k, v in TEAM_CODE_TO_NAME.items()}
TEAM_NAME_TO_CODE["SSG"] = "SK"


@dataclass
class GameResult:
    game_id: str
    date_str: str
    date_text: str
    time: str
    stadium: str
    away_code: str
    home_code: str
    away_name: str
    home_name: str
    away_score: int | None
    home_score: int | None
    is_finished: bool
    is_cancelled: bool
    cancel_reason: str
    starting_pitcher_away: str
    starting_pitcher_home: str
    winning_pitcher: str
    losing_pitcher: str
    save_pitcher: str
    series_game_count: int


def fetch_games(target_date: date | None = None) -> list[GameResult]:
    """지정 날짜의 KBO 경기 결과를 가져온다. None이면 어제."""
    if target_date is None:
        target_date = date.today() - timedelta(days=1)

    date_str = target_date.strftime("%Y%m%d")
    logger.info(f"Fetching KBO games for {date_str}")

    try:
        resp = requests.post(
            GAME_LIST_URL,
            json={"leId": "1", "srId": "0,9", "date": date_str},
            headers={
                "Content-Type": "application/json; charset=utf-8",
                "Accept": "application/json",
                "Referer": f"{KBO_BASE}/Schedule/GameCenter/Main.aspx",
            },
            timeout=15,
        )
        resp.raise_for_status()
    except requests.RequestException as e:
        logger.error(f"KBO game list request failed: {e}")
        return []

    raw_text = resp.text
    try:
        decoder = json.JSONDecoder()
        data, _ = decoder.raw_decode(raw_text)
    except json.JSONDecodeError:
        logger.error(f"Failed to parse KBO game list JSON (len={len(raw_text)})")
        return []

    raw_games = data.get("game", [])
    if not raw_games:
        logger.info(f"No games found for {date_str}")
        return []

    results = []
    for g in raw_games:
        away_code = g.get("AWAY_ID", "")
        home_code = g.get("HOME_ID", "")
        away_score_raw = g.get("T_SCORE_CN")
        home_score_raw = g.get("B_SCORE_CN")
        game_state = str(g.get("GAME_STATE_SC", ""))

        away_score = int(away_score_raw) if away_score_raw and str(away_score_raw).isdigit() else None
        home_score = int(home_score_raw) if home_score_raw and str(home_score_raw).isdigit() else None

        results.append(GameResult(
            game_id=g.get("G_ID", ""),
            date_str=g.get("G_DT", date_str),
            date_text=g.get("G_DT_TXT", ""),
            time=g.get("G_TM", ""),
            stadium=g.get("S_NM", ""),
            away_code=away_code,
            home_code=home_code,
            away_name=TEAM_CODE_TO_NAME.get(away_code, g.get("AWAY_NM", away_code)),
            home_name=TEAM_CODE_TO_NAME.get(home_code, g.get("HOME_NM", home_code)),
            away_score=away_score,
            home_score=home_score,
            is_finished=(game_state == "3"),
            is_cancelled=(str(g.get("CANCEL_SC_ID", "0")) != "0"),
            cancel_reason=g.get("CANCEL_SC_NM", ""),
            starting_pitcher_away=(g.get("T_PIT_P_NM") or "").strip(),
            starting_pitcher_home=(g.get("B_PIT_P_NM") or "").strip(),
            winning_pitcher=(g.get("W_PIT_P_NM") or "").strip(),
            losing_pitcher=(g.get("L_PIT_P_NM") or "").strip(),
            save_pitcher=(g.get("SV_PIT_P_NM") or "").strip(),
            series_game_count=g.get("VS_GAME_CN", 0),
        ))

    logger.info(f"Fetched {len(results)} games for {date_str}")
    return results


def get_my_team_game(games: list[GameResult], team_name: str) -> GameResult | None:
    """내 팀(예: 롯데) 경기를 찾는다."""
    for g in games:
        if team_name in g.away_name or team_name in g.home_name:
            return g
    return None
