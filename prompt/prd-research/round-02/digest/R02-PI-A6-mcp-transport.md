---
id: R02-PI-A6-mcp-transport
round: 2
teammate: PI
axis_id: A6
axis_name: MCP 서버 통신 (4 transport·재연결·SaaS connector 식별)
canonical_axis: mcp-transport
kind: digest
created_at: 2026-05-17
source_question: |
  MCP transport·timeout·streaming·재연결 정책. 1차 미해결 #3 (mcp__claude_ai_* SaaS 여부) + #7 검증.
sources:
  - https://code.claude.com/docs/en/mcp
  - https://sunpeak.ai/blogs/what-are-claude-connectors/
linked:
  - R02-PI-full
  - R01-X-saas-flag-inventory
extracted_from: R02-PI-full
extracts_sections: ["§F MCP 서버 통신 (#3, #7 결론)"]
tradeoffs:
  - "1.1 KIS/Alpaca 등 모든 데이터 소스 stdio MCP wrap vs 1.2 stdio 재연결 미지원 → 24/7 운영 데드락"
choices_count: 4  # stdio / streamable-HTTP / SSE(deprecated) / WebSocket
status: final
confidence: high
unresolved:
  - "WebSocket transport schema 존재하나 docs 빈약 (실험적 추정)"
saas_flag: true
notes: |
  1차 #3 verified: mcp__claude_ai_* = SaaS proxy (Anthropic cloud 인프라 발신).
  ENABLE_CLAUDEAI_MCP_SERVERS=false로 disable. 본 환경 Figma/Gmail/Calendar/Notion 6종 모두 SaaS-FLAG.
  1차 #7 verified: stdio 재연결 없음, HTTP/SSE 지수 백오프 최대 5회.
---

# R02-PI-A6: MCP 서버 통신

## 6-field

**작동 원리**
4 transport: **stdio / streamable-HTTP / SSE(deprecated) / WebSocket**. stdio는 자식 프로세스 spawn + stdin/stdout JSON-RPC. HTTP/SSE는 원격 URL. **자동 재연결: HTTP/SSE 지수 백오프 최대 5회, stdio 재연결 없음**. MCP tool 네이밍 `mcp__<server>__<tool>`. ENABLE_TOOL_SEARCH=true(default)면 tool schema deferred 로드.

**전제 조건**
- `claude mcp add` CLI 또는 `.mcp.json` / `~/.claude.json` 설정
- project-scope `.mcp.json`은 첫 사용 시 사용자 approval

**Timeout / Output**
- `MCP_TIMEOUT` 환경변수 (default 미공개, 예시 10,000ms)
- `MAX_MCP_OUTPUT_TOKENS` default **25,000**, 경고 임계 10,000
- `alwaysLoad: true` startup connect = **5초 hardcap** (`MCP_CONNECTION_NONBLOCKING=1`이어도 적용)

**트레이드오프**
- 1.1: KIS / Alpaca / yfinance / TradingView를 stdio MCP server로 wrap → 단일 인터페이스. `alwaysLoad: true`로 deferred 우회. project-scope `.mcp.json` 커밋으로 팀 공유.
- 1.2: stdio 재연결 미지원 → 장시간 자동매매 중 MCP server crash 시 수동 `/mcp` 필요. 25K MAX_MCP_OUTPUT_TOKENS → 큰 결과는 disk persist + file reference로 치환 (모델은 직접 못 봄).

**한계 (1차 #3 결론)**
- **`mcp__claude_ai_*` = SaaS proxy (Anthropic cloud connector)**. `claude.ai/customize/connectors` 등록한 remote MCP, OAuth 토큰 사용. **본 환경 Figma / Gmail / Google Calendar / Notion / (이전) Telegram 모두 SaaS-FLAG**. `ENABLE_CLAUDEAI_MCP_SERVERS=false claude`로 disable.
- WebSocket transport는 schema에 존재하나 docs 빈약 (실험적 추정)
- Plugin MCP는 `${CLAUDE_PLUGIN_ROOT}` 치환 자동, 일반 `.mcp.json`은 default 필수

**반증/실패**
GitHub Issue: stdio server가 crash해도 무한 재시도 없이 fail mark (의도된 동작). plugin MCP `disabled` flag가 일부 버전에서 무시 보고.

**로컬 실행 태그**
- stdio MCP server: **[LOCAL-OK]**
- HTTP/SSE/WebSocket remote MCP: **[LOCAL-PARTIAL]** (self-host로 [LOCAL-OK] 전환 가능)
- `mcp__claude_ai_*` connectors: **[LOCAL-BLOCKED] + SaaS-FLAG**

## PRD 함의

- 자동매매 세션 시작 시 `ENABLE_CLAUDEAI_MCP_SERVERS=false` 강제 (anchor ② 정책).
- stdio MCP는 supervisor + 재기동 hook 메커니즘 필요 (24/7 운영 데드락 회피).
- 큰 데이터(시세 JSON 200KB+)는 pre-summarization 또는 file reference 처리 (25K cap 회피).

## Sources

- https://code.claude.com/docs/en/mcp
- https://sunpeak.ai/blogs/what-are-claude-connectors/
