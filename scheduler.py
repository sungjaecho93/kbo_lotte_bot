#!/usr/bin/env python3
"""매일 지정 시간에 KBO 일일 리포트를 전송하는 스케줄러"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import schedule
import pytz
from datetime import datetime

from config.settings import Settings
from main import run_report
from utils.logger import setup_logger


def scheduled_job(settings: Settings):
    tz = pytz.timezone(settings.timezone)
    now = datetime.now(tz)
    logger = setup_logger(settings.log_level)
    logger.info(f"Scheduled job triggered at {now.strftime('%Y-%m-%d %H:%M:%S %Z')}")
    run_report(settings)


def run_scheduler():
    try:
        settings = Settings.load()
    except Exception as e:
        print(f"설정 로드 실패: {e}")
        sys.exit(1)

    logger = setup_logger(settings.log_level)

    logger.info("=" * 50)
    logger.info("KBO Bot Scheduler Starting")
    logger.info(f"Report time: {settings.report_time} ({settings.timezone})")
    logger.info(f"My team: {settings.my_team}")
    logger.info("=" * 50)

    schedule.every().day.at(settings.report_time).do(scheduled_job, settings)

    logger.info(f"Scheduled daily report at {settings.report_time}")
    logger.info("Running... Press Ctrl+C to stop")

    try:
        while True:
            schedule.run_pending()
            time.sleep(60)
    except KeyboardInterrupt:
        logger.info("Scheduler stopped")
        sys.exit(0)


if __name__ == "__main__":
    run_scheduler()
