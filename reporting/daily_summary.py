"""매일 아침 전송하는 종합 리포트 조합"""
from datetime import date

from datasources.kbo_games import GameResult, get_my_team_game
from datasources.kbo_standings import TeamStanding
from datasources.kbo_leaders import HitterLeader, PitcherLeader
from reporting.game_report import format_my_team_game, format_all_games_summary


def format_standings(standings: list[TeamStanding], my_team: str) -> str:
    """순위표를 텔레그램 메시지로 포맷한다."""
    if not standings:
        return ""

    lines = ["📊 2026 KBO 순위표"]
    for s in standings:
        marker = " ← 우리 팀" if my_team in s.team else ""
        lines.append(
            f"{s.rank:2d}. {s.team:4s} {s.wins}승 {s.losses}패 {s.draws}무 "
            f"({s.win_rate}) {s.streak}{marker}"
        )

    return "\n".join(lines)


def format_leaders(
    hitters: list[HitterLeader],
    pitchers: list[PitcherLeader],
    my_team: str,
) -> str:
    """시즌 리더를 요약한다."""
    lines = ["🏅 시즌 리더"]

    if hitters:
        top = hitters[0]
        lines.append(f"타율: {top.name}({top.team}) {top.avg}")
        hr_leader = max(hitters, key=lambda h: h.hr, default=None)
        if hr_leader and hr_leader.hr > 0:
            lines.append(f"홈런: {hr_leader.name}({hr_leader.team}) {hr_leader.hr}")
        rbi_leader = max(hitters, key=lambda h: h.rbi, default=None)
        if rbi_leader and rbi_leader.rbi > 0:
            lines.append(f"타점: {rbi_leader.name}({rbi_leader.team}) {rbi_leader.rbi}")
        runs_leader = max(hitters, key=lambda h: h.runs, default=None)
        if runs_leader and runs_leader.runs > 0:
            lines.append(f"득점: {runs_leader.name}({runs_leader.team}) {runs_leader.runs}")

    if pitchers:
        era_top = pitchers[0]
        lines.append(f"방어율: {era_top.name}({era_top.team}) {era_top.era}")
        wins_leader = max(pitchers, key=lambda p: p.wins, default=None)
        if wins_leader and wins_leader.wins > 0:
            lines.append(f"승수: {wins_leader.name}({wins_leader.team}) {wins_leader.wins}")
        sv_leader = max(pitchers, key=lambda p: p.saves, default=None)
        if sv_leader and sv_leader.saves > 0:
            lines.append(f"세이브: {sv_leader.name}({sv_leader.team}) {sv_leader.saves}")
        so_leader = max(pitchers, key=lambda p: p.strikeouts, default=None)
        if so_leader and so_leader.strikeouts > 0:
            lines.append(f"탈삼진: {so_leader.name}({so_leader.team}) {so_leader.strikeouts}")

    return "\n".join(lines)


def _find_my_team_notes(
    hitters: list[HitterLeader],
    pitchers: list[PitcherLeader],
    my_team: str,
) -> str:
    """내 팀 선수 중 시즌 리더에 이름을 올린 선수를 표시한다."""
    my_hitters = [h for h in hitters if my_team in h.team]
    my_pitchers = [p for p in pitchers if my_team in p.team]

    if not my_hitters and not my_pitchers:
        return ""

    lines = [f"🔍 {my_team} 선수 시즌 현황"]
    for h in my_hitters[:5]:
        extras = []
        if h.hits: extras.append(f"{h.hits}안타")
        if h.hr: extras.append(f"{h.hr}홈런")
        if h.rbi: extras.append(f"{h.rbi}타점")
        if h.runs: extras.append(f"{h.runs}득점")
        lines.append(f"• {h.name} 타율 {h.avg} ({' '.join(extras)})")
    for p in my_pitchers[:5]:
        lines.append(f"• {p.name} 방어율 {p.era} ({p.wins}승 {p.saves}세 {p.strikeouts}K)")

    return "\n".join(lines)


def build_daily_report(
    games: list[GameResult],
    standings: list[TeamStanding],
    hitters: list[HitterLeader],
    pitchers: list[PitcherLeader],
    my_team: str = "롯데",
) -> str:
    """전체 일일 리포트를 조합한다."""
    sections: list[str] = []
    today_str = date.today().strftime("%Y.%m.%d")

    header = f"🌅 KBO 모닝 브리핑 ({today_str})"
    sections.append(header)

    if not games:
        sections.append("📌 어제는 KBO 경기가 없었습니다. (휴식일)")
    else:
        my_game = get_my_team_game(games, my_team)
        if my_game:
            sections.append(format_my_team_game(my_game, my_team))
        else:
            sections.append(f"📌 {my_team} 경기는 어제 없었습니다.")

        sections.append(format_all_games_summary(games))

    if standings:
        sections.append(format_standings(standings, my_team))

    if hitters or pitchers:
        sections.append(format_leaders(hitters, pitchers, my_team))

    team_notes = _find_my_team_notes(hitters, pitchers, my_team)
    if team_notes:
        sections.append(team_notes)

    return "\n\n".join(sections)
