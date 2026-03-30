"""경기 결과 메시지 포맷터"""
from datasources.kbo_games import GameResult


def format_my_team_game(game: GameResult, my_team: str) -> str:
    """내 팀 경기를 상세하게 포맷한다."""
    if game.is_cancelled:
        return (
            f"⚾ {game.away_name} vs {game.home_name}\n"
            f"📍 {game.stadium} | {game.date_text} {game.time}\n"
            f"❌ {game.cancel_reason}"
        )

    is_home = my_team in game.home_name
    my_score = game.home_score if is_home else game.away_score
    opp_score = game.away_score if is_home else game.home_score

    if my_score is None or opp_score is None:
        result_text = "경기 전"
        result_emoji = "🔜"
    elif my_score > opp_score:
        result_text = "승"
        result_emoji = "🏆"
    elif my_score < opp_score:
        result_text = "패"
        result_emoji = "😞"
    else:
        result_text = "무"
        result_emoji = "🤝"

    lines = [
        f"⚾ {game.away_name} vs {game.home_name}",
        f"📍 {game.stadium} | {game.date_text} {game.time}",
        "",
    ]

    if game.is_finished:
        lines.append(
            f"{result_emoji} 결과: {game.away_name} {game.away_score} - "
            f"{game.home_score} {game.home_name} ({result_text})"
        )

        pitcher_lines = []
        if game.starting_pitcher_away:
            lines.append(
                f"📋 선발: {game.away_name} {game.starting_pitcher_away} "
                f"vs {game.home_name} {game.starting_pitcher_home}"
            )
        if game.winning_pitcher:
            wp = f"승: {game.winning_pitcher}"
            lp = f"패: {game.losing_pitcher}" if game.losing_pitcher else ""
            sv = f"세: {game.save_pitcher}" if game.save_pitcher else ""
            pitcher_parts = [wp, lp, sv]
            lines.append("⚡ " + " | ".join(p for p in pitcher_parts if p))

    return "\n".join(lines)


def format_all_games_summary(games: list[GameResult]) -> str:
    """전체 경기 결과를 한 줄씩 요약한다."""
    if not games:
        return "📋 오늘은 KBO 경기가 없습니다."

    first_game = games[0]
    date_text = first_game.date_text or first_game.date_str
    lines = [f"📋 KBO {date_text} 전체 결과"]

    for g in games:
        if g.is_cancelled:
            lines.append(f"• {g.away_name} vs {g.home_name} ({g.cancel_reason})")
            continue

        if not g.is_finished:
            lines.append(f"• {g.away_name} vs {g.home_name} ({g.time} 예정)")
            continue

        pitcher_info = ""
        if g.winning_pitcher:
            pitcher_info = f" (승: {g.winning_pitcher})"

        lines.append(
            f"• {g.away_name} {g.away_score}-{g.home_score} {g.home_name}{pitcher_info}"
        )

    return "\n".join(lines)
