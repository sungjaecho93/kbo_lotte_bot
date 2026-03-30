#!/usr/bin/env python3
"""
KBO 롯데 자이언츠 텔레그램 봇
매일 아침 전일 KBO 경기 결과, 순위, 시즌 리더를 텔레그램으로 전송
"""
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from config.settings import Settings
from datasources.kbo_games import fetch_games
from datasources.kbo_standings import fetch_standings
from datasources.kbo_leaders import fetch_hitter_leaders, fetch_pitcher_leaders
from reporting.daily_summary import build_daily_report
from notifier.telegram import TelegramNotifier
from utils.logger import setup_logger


def run_report(settings: Settings, target_date: date | None = None) -> bool:
    """일일 리포트를 생성하고 전송한다."""
    logger = setup_logger(settings.log_level)
    logger.info("=" * 50)
    logger.info("KBO Daily Report - Starting")
    logger.info("=" * 50)

    if target_date is None:
        target_date = date.today() - timedelta(days=1)

    logger.info(f"Target date: {target_date}")

    games = fetch_games(target_date)

    if not games:
        logger.info(f"No games on {target_date} — skipping notification")
        return True

    standings = fetch_standings()
    hitters = fetch_hitter_leaders(top_n=10)
    pitchers = fetch_pitcher_leaders(top_n=10)

    report = build_daily_report(
        games=games,
        standings=standings,
        hitters=hitters,
        pitchers=pitchers,
        my_team=settings.my_team,
    )

    logger.info(f"Report generated ({len(report)} chars)")

    notifier = TelegramNotifier(
        bot_token=settings.telegram_bot_token,
        chat_id=settings.telegram_chat_id,
    )

    success = notifier.send(report)
    if success:
        logger.info("Report sent successfully")
    else:
        logger.error("Failed to send report")

    return success


def main():
    import argparse

    parser = argparse.ArgumentParser(description="KBO Daily Report Bot")
    parser.add_argument("--date", help="Target date (YYYY-MM-DD). Default: yesterday")
    parser.add_argument("--dry-run", action="store_true", help="Print report without sending")
    args = parser.parse_args()

    try:
        settings = Settings.load()
    except Exception as e:
        print(f"설정 로드 실패: {e}")
        print("kbo_bot/.env 파일을 확인하세요. .env.example 참고.")
        sys.exit(1)

    target_date = None
    if args.date:
        target_date = date.fromisoformat(args.date)

    if args.dry_run:
        if target_date is None:
            target_date = date.today() - timedelta(days=1)
        setup_logger(settings.log_level)

        games = fetch_games(target_date)

        if not games:
            print(f"⏸ {target_date} — 경기 없음. 알림을 보내지 않습니다.")
            return

        standings = fetch_standings()
        hitters = fetch_hitter_leaders(top_n=10)
        pitchers = fetch_pitcher_leaders(top_n=10)

        report = build_daily_report(
            games=games,
            standings=standings,
            hitters=hitters,
            pitchers=pitchers,
            my_team=settings.my_team,
        )
        print(report)
        return

    run_report(settings, target_date)


if __name__ == "__main__":
    main()
