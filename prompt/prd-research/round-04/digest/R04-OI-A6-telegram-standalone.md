---
id: R04-OI-A6-telegram-standalone
round: 4
teammate: OI
axis_id: A6
axis_name: Telegram bot standalone (MCP 우회) + HITL channel 2nd
canonical_axis: telegram-bot-standalone
kind: digest
extracted_from: R04-OI-full
extracts_sections: ["§3.4 Telegram bot + §8 본 채널 활성화 평가"]
tradeoffs: ["mobile push 우수 vs 한국 ISP 차단 + Telegram CN governance"]
choices_count: 1
created_at: 2026-05-19
status: final
confidence: high
source_question: "`telegram MCP` disconnected 시에도 본 워크플로우는 python-telegram-bot v21 standalone 운영. HITL 2nd channel."
sources: []
linked: [R04-OI-full, R04-OI-A7-desktop-notify, R04-OI-A8-hitl-multi-channel]
saas_flag: true
---

# OI A6 — Telegram Bot Standalone

## MCP 끊김 무관

- `mcp__claude_ai_*` connectors = SaaS-FLAG (R02-X 1-5), 자동매매 세션 `ENABLE_CLAUDEAI_MCP_SERVERS=false`
- `claude.ai Telegram MCP` 본 환경 disconnected — 정책/credential 추정
- **본 워크플로우 Telegram 알림은 MCP 의존하지 않음** — python-telegram-bot v21+ standalone

## 봇 토큰 발급 + 시크릿

1. @BotFather `/newbot` → 토큰 `1234567890:ABC...`
2. `getUpdates` 호출 → 본인 `chat.id` 확인
3. **시크릿 저장**: Windows Credential Manager (`cmdkey /generic:AgenticWorkflow/TelegramBot`) — R04-AI-A3

```python
import keyring
TOKEN = keyring.get_password("AgenticWorkflow/TelegramBot", "bot")
```

## 봇 구조 (python-telegram-bot v21)

```python
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler

ALLOWED_USER_IDS = {int(x) for x in os.environ["TELEGRAM_ALLOWED_USERS"].split(",")}

def auth_required(handler):
    async def wrapper(update, ctx):
        uid = update.effective_user.id
        if uid not in ALLOWED_USER_IDS:
            await update.message.reply_text(f"❌ Unauthorized (uid={uid})")
            return
        return await handler(update, ctx)
    return wrapper

@auth_required
async def cmd_pending(update, ctx):
    """List pending HITL requests + inline keyboard"""
    pending = list(Path(".workflow/hitl/pending").glob("*.json"))
    for p in pending[:5]:
        req = json.loads(p.read_text())
        kb = InlineKeyboardMarkup([[
            InlineKeyboardButton("✅ Approve", callback_data=f"approve:{req['id']}"),
            InlineKeyboardButton("❌ Reject", callback_data=f"reject:{req['id']}")]])
        await update.message.reply_text(
            f"<b>HITL #{req['id']}</b>\nBR: {req['blast_radius']}\n"
            f"Action: {req['action']}\nReasoning: {req['reasoning'][:500]}",
            parse_mode="HTML", reply_markup=kb)

@auth_required
async def cmd_kill(update, ctx):
    """Emergency kill-switch"""
    Path(".control/KILL").write_text(f"engaged_by=telegram\nuid={update.effective_user.id}\nts={time.time()}\n")
    await update.message.reply_text("🛑 Kill-switch ENGAGED.")

# Daily summary 23:00 UTC = 08:00 KST
app.job_queue.run_daily(daily_summary, time=time(hour=23, minute=0, tzinfo=UTC))
app.run_polling()
```

## 우선순위 routing

| Priority | 트리거 | 채널 | 동작 |
|---|---|---|---|
| P0 | kill-switch, broker 30분 끊김, PnL ≤-2% | Telegram + ntfy + win11toast + SMTP | 즉시. 야간 발화. |
| P1 | drawdown 5%, schema <95% | Telegram + win11toast | 인지. 야간 mute. |
| P2 | retry storm, HITL >5/h | Telegram | 정보. 야간 mute. |
| P3 | INFO | 파일만 | 알림 X |

## 활성화 체크리스트

1. BotFather 토큰 + Win Credential Manager 저장
2. `TELEGRAM_ALLOWED_USERS` whitelist 본인 user_id
3. `python-telegram-bot==21.8` (2026-05 latest)
4. `observability/telegram_bot.py` Windows Task Scheduler 자동 시작
5. **Telegram 2FA 활성** (본인 계정 탈취 시 봇 제어권 양도 방지)
6. **메시지 텍스트 secret/PII 금지** — `output_secret_filter.py` outgoing 적용 (R04-AI-A7)
7. **Webhook 미사용** — long polling (외부 IP 노출 불필요)
8. Alert message trace link 만 (raw content 금지)

## 한계

- Telegram outage / 한국 ISP 차단 → ntfy or SMTP fallback 의무
- Telegram CN/SG governance — bot E2EE 불가, content/metadata leak
- 4096 char 제한 → 긴 trace 파일 첨부 또는 Langfuse URL
- 한국 자본시장법: 본인 single user → 회피 가능, round-05 확인

## LOCAL 태그

- python-telegram-bot daemon: [LOCAL-OK]
- Telegram Bot API endpoint: [LOCAL-PARTIAL] + [SaaS-FLAG]
