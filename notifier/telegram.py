"""텔레그램 메시지 전송 모듈"""
import requests
from loguru import logger

TELEGRAM_API = "https://api.telegram.org"
MAX_MESSAGE_LENGTH = 4096


class TelegramNotifier:
    def __init__(self, bot_token: str, chat_id: str):
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.base_url = f"{TELEGRAM_API}/bot{bot_token}"

    def send(self, text: str, parse_mode: str | None = None) -> bool:
        """메시지를 전송한다. 4096자 초과 시 분할 전송."""
        if len(text) <= MAX_MESSAGE_LENGTH:
            return self._send_single(text, parse_mode)

        chunks = self._split_message(text)
        success = True
        for chunk in chunks:
            if not self._send_single(chunk, parse_mode):
                success = False
        return success

    def _send_single(self, text: str, parse_mode: str | None = None) -> bool:
        payload = {
            "chat_id": self.chat_id,
            "text": text,
        }
        if parse_mode:
            payload["parse_mode"] = parse_mode

        try:
            resp = requests.post(
                f"{self.base_url}/sendMessage",
                json=payload,
                timeout=30,
            )
            if resp.status_code == 200:
                logger.info(f"Message sent ({len(text)} chars)")
                return True
            else:
                logger.error(f"Telegram API error: {resp.status_code} - {resp.text[:200]}")
                return False
        except requests.RequestException as e:
            logger.error(f"Telegram send failed: {e}")
            return False

    @staticmethod
    def _split_message(text: str) -> list[str]:
        """긴 메시지를 섹션 단위로 분할한다."""
        chunks = []
        current = ""

        for line in text.split("\n"):
            if len(current) + len(line) + 1 > MAX_MESSAGE_LENGTH - 50:
                if current:
                    chunks.append(current.strip())
                current = line + "\n"
            else:
                current += line + "\n"

        if current.strip():
            chunks.append(current.strip())

        return chunks
