---
id: R01-WA-A4-claudemd-hierarchy
round: 1
teammate: WA
axis_id: A4
axis_name: CLAUDE.md 계층 메모리
canonical_axis: claudemd-hierarchy
kind: digest
extracted_from: R01-WA-full
extracts_sections: ["Branch A §1-A.4", "Branch B §2-B.4"]
created_at: 2026-05-17
status: final
confidence: medium
source_question: |
  단일 vs 계층 분할, import 패턴, 토큰 비용, 로드 순서·우선순위. 주식 도메인 계층 제안.
sources: []
linked:
  - R01-WA-full
  - R01-SS-A2-maintenance
choices_count: 2
tradeoffs:
  - "토큰 비용 vs 정책 명확성"
  - "단일 파일 가독성 vs 계층 분할 관리 부담"
saas_flag: false
notes: |
  부모 프로젝트의 "단일 SOT + 계층 메모리" 원칙과 합치. SS §1.2는 CLAUDE.md 비대화를
  6개월 후 1순위 위험으로 지목. 본 보고서와 결합 필요.
---

# CLAUDE.md 계층 메모리 (WA × A4)

## 단일 파일 vs 계층 분할

부모 프로젝트 원칙 = "단일 파일 SOT + 계층적 메모리". CLAUDE.md를 **단일 파일로 두되 import 구문(`@path/to/file`)으로 계층화**가 적합.

## 토큰 비용

- CLAUDE.md는 매 세션 시작 시 로드 → 길수록 비용·지연 증가.
- **권장 패턴**:
  - 평소: 핵심 정책(거래 시간·최대 포지션·보안 규칙)만 CLAUDE.md에
  - 도메인별 상세: `@docs/kr_market.md`, `@docs/us_market.md`처럼 import

## 로드 순서·우선순위 (공식 문서 기반)

```
프로젝트 CLAUDE.md > 유저 ~/.claude/CLAUDE.md > 디렉토리별 CLAUDE.md
```

- 충돌 시 "프로젝트 우선" 명시되나 실효 결합 방식은 단순 concat에 가까운 것으로 알려짐 (확인 필요).

## 주식 도메인 계층 제안 (선택지)

```
프로젝트 루트 CLAUDE.md
├── 보안·금지 사항·SOT 경로·트레이딩 시간대(KST/EST)  (인라인)
├── @docs/policies/risk.md          (포지션 한도·손절 룰·최대 회전율)
├── @docs/playbooks/screening.md    (시장별 스크리닝 매뉴얼)
├── @docs/playbooks/order.md        (주문 빌더 규칙·주문 유형 매트릭스)
└── .claude/agents/*.md             (각 sub-agent 시스템 프롬프트, 별도 컨텍스트)
```

### Branch B 추가 import 후보
- `@docs/integrations/kis.md`, `@docs/integrations/alpaca.md` — 외부 API별 정책
- `@docs/mcp/inventory.md` — MCP 서버 목록·버전·로컬 작동 확인 일자

**Branch B 주의**: 외부 통합 문서가 길어지기 쉬움. CLAUDE.md에 import하지 말고 sub-agent가 필요 시에만 읽는 패턴 권장.

## 계층 깊이 한계

- 6~10개 파일 수준이 인지부담 한계로 보임 (추측).
- 3단계 이상 중첩 시 동작 미확인 (A-P5 파킹 로트).

## SS § 결합 (CLAUDE.md 비대화 위험)

SS §1.2가 지목한 위험:
- "CLAUDE.md: 3~6개월 후 10k~30k 토큰 도달 추측. 그 시점부터 main agent의 매 호출이 만성 비용 증가."

**상쇄 정책 제안**:
- CLAUDE.md 총 토큰 상한 (예: 8k) 명시
- 분기별 다이어트 (사용자 결재 후 import 파일 통폐합)
- 도메인 상세는 sub-agent 시스템 프롬프트로 격리 (자체 컨텍스트)

## PRD 작성 시 결정 포인트

- 계층 구조의 최종 안 (위 제안의 변형 또는 채택).
- CLAUDE.md 토큰 상한 정책 (NFR로 §12에 명시).
- import 깊이 한계 검증 (A-P5 unverified-facts).
- sub-agent 시스템 프롬프트 vs CLAUDE.md import의 역할 분담.
