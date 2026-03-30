"""KBO 봇 설정"""
import os
from pathlib import Path
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    telegram_bot_token: str = Field(..., alias="TELEGRAM_BOT_TOKEN")
    telegram_chat_id: str = Field(..., alias="TELEGRAM_CHAT_ID")
    report_time: str = Field(default="08:00", alias="REPORT_TIME")
    timezone: str = Field(default="Asia/Seoul", alias="TIMEZONE")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    my_team: str = Field(default="롯데", alias="MY_TEAM")

    model_config = {
        "env_file": str(Path(__file__).parent.parent / ".env"),
        "env_file_encoding": "utf-8",
        "populate_by_name": True,
    }

    @classmethod
    def load(cls) -> "Settings":
        return cls()
