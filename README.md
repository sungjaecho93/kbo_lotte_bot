# KBO 롯데 자이언츠 텔레그램 봇

매일 아침 KBO 전 경기 결과, 순위, 시즌 리더를 텔레그램으로 전송. 롯데 자이언츠 경기를 중심으로 상세 리포트 제공.

## 기능

- 롯데 자이언츠 경기 상세 (스코어, 선발/승리/패전/세이브 투수)
- KBO 전체 경기 결과 요약
- 10개 팀 순위표 (승률, 게임차, 연속)
- 시즌 리더 (타율, 홈런, 타점, 방어율, 승수, 세이브, 탈삼진)
- 롯데 선수 시즌 현황 트래킹

## 빠른 시작

```bash
cd kbo_bot
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# .env 설정 (필수)
cp .env.example .env
# TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID 입력

# 수동 실행 (어제 경기)
python3 main.py

# 특정 날짜
python3 main.py --date 2026-03-29

# 전송 없이 미리보기
python3 main.py --dry-run

# 매일 자동 실행 (08:00 KST)
python3 scheduler.py
```

## 데이터 소스

| 소스 | 데이터 | 방식 |
|------|--------|------|
| KBO 공식 사이트 (`GetKboGameList` API) | 경기 결과, 투수 기록 | POST JSON |
| KBO 순위표 (`TeamRankDaily.aspx`) | 10개 팀 순위 | HTML 파싱 |
| KBO 타자 기록 (`HitterBasic/Basic1.aspx`) | 시즌 타격 리더 | HTML 파싱 |
| KBO 투수 기록 (`PitcherBasic/Basic1.aspx`) | 시즌 투수 리더 | HTML 파싱 |

## 프로젝트 구조

```
kbo_bot/
├── main.py              # 엔트리포인트
├── scheduler.py         # 매일 자동 실행
├── config/settings.py   # 환경 설정
├── datasources/
│   ├── kbo_games.py     # 경기 결과 API
│   ├── kbo_standings.py # 순위표 스크래퍼
│   └── kbo_leaders.py   # 시즌 리더 스크래퍼
├── reporting/
│   ├── game_report.py   # 경기 포맷터
│   └── daily_summary.py # 종합 리포트 조합
├── notifier/telegram.py # 텔레그램 전송
└── data/
    └── lotte_giants_history.md  # 롯데 역사 가이드
```

## 설정

`.env` 파일:

| 변수 | 설명 | 기본값 |
|------|------|--------|
| `TELEGRAM_BOT_TOKEN` | 텔레그램 봇 토큰 (필수) | - |
| `TELEGRAM_CHAT_ID` | 수신 채팅 ID (필수) | - |
| `REPORT_TIME` | 전송 시각 (HH:MM) | `08:00` |
| `TIMEZONE` | 타임존 | `Asia/Seoul` |
| `MY_TEAM` | 관심 팀 | `롯데` |
