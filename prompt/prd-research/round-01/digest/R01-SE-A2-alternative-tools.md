---
id: R01-SE-A2-alternative-tools
round: 1
teammate: SE
axis_id: A2
axis_name: 백테스트·트레이딩 대안 도구 비교
canonical_axis: alternative-tools
kind: digest
extracted_from: R01-SE-full
extracts_sections: ["§1-C", "§2-B 백테스트 엔진"]
created_at: 2026-05-17
status: final
confidence: medium
source_question: |
  Branch A/B에서 활용 가능한 대안 도구 (백테스트 엔진 위주) 3+ 비교.
  로컬 작동 가능 여부·라이선스·한국 시장 지원·강·약점.
sources:
  - https://medium.com/@trading.dude/battle-tested-backtesters-comparing-vectorbt-zipline-and-backtrader-for-financial-strategy-dee33d33a9e0
  - https://autotradelab.com/blog/backtrader-vs-nautilusttrader-vs-vectorbt-vs-zipline-reloaded
  - https://www.quantconnect.com/docs/v2/lean-cli
  - https://nautilustrader.io/
linked:
  - R01-SE-full
  - R01-X-saas-flag-inventory
choices_count: 8
tradeoffs:
  - "속도(vectorbt) vs 정확도(backtrader event-driven)"
  - "production-grade(Lean, Nautilus) vs 학습 곡선"
  - "라이선스 자유(OSS) vs 기능(PRO 유료)"
  - "한국 시장 지원 ✗"
saas_flag: true  # QuantConnect Cloud, OctoBot/Hummingbot Cloud 항목 포함
notes: |
  Phase 1 권장: vectorbt OSS (파라미터 robustness) + backtrader (단일 검증) 이중.
  Lean Cloud / OctoBot Cloud / Hummingbot Cloud는 SaaS-FLAG.
---

# 백테스트·트레이딩 대안 도구 비교 (SE × A2)

## 도구 비교표 (8개)

| 도구 | 로컬 가능 | 라이선스 | 한국 시장 | 강점 | 약점 |
|---|---|---|---|---|---|
| **Backtrader** (Python) | ◎ | GPLv3 | △ (가격 데이터 별도) | 가장 쉬운 idea→live 경로, swing 트레이더 친화 | 속도 느림, 분/틱 처리 약함 |
| **vectorbt** (OSS) / **PRO** (유료) | ◎ | OSS Apache 2.0 / PRO 유료 | △ | NumPy 벡터화·Numba JIT — 가장 빠름. 대용량 파라미터 스윕 강 | event-driven 정확도 △, 학습 곡선 高 |
| **zipline-reloaded** | ◎ | Apache 2.0 | △ | Pipeline API로 dynamic universe + factor research 최강 | 분 데이터 느림, 라이브 트레이딩 본격 지원 ✗ |
| **NautilusTrader** | ◎ | LGPLv3 | △ (다자산 추상) | Rust 코어, nanosecond, deterministic event-driven, 백테스트→라이브 동일 코드 | 학습 곡선 매우 高, 커뮤니티 작음 |
| **QuantConnect Lean CLI** | ◎ (Docker on-premise) | Apache 2.0 | ✗ (공식 KRX 데이터셋 미발견 — 추측) | 백테스트·최적화·라이브 통합 production-grade. KRX/Alpaca/IBKR adapter | Docker 의존. **Cloud 모드는 SaaS → 회피** |
| **Freqtrade** | ◎ | GPLv3 | ✗ stock 미지원 | crypto 한정. ML 워크플로우 자기참조 강함 | **stock 도메인 부적합 — 제외** |
| **Hummingbot / OctoBot** | ◎ OSS / ✗ Cloud | Apache 2.0 / 자체 | ✗ stock 미지원 | crypto market-making | **stock 도메인 부적합 — 제외**. **Cloud 모드는 SaaS → 회피** |
| **backtesting.py** | ◎ | AGPL | △ | 1파일 학습 쉬움 | 멀티에셋·portfolio 빈약 |

## SaaS-FLAG 적용 (R01-X-saas-flag-inventory 참조)

| 도구 | SaaS 부분 | 차단 사유 |
|---|---|---|
| QuantConnect | Cloud Backtest 모드 | 백테스트 데이터·결과 외부 거주 |
| OctoBot Cloud | $9.99/mo 호스팅 | 호스팅 SaaS |
| Hummingbot Cloud | 호스팅 | 호스팅 SaaS |

→ OSS·Lean CLI·Hummingbot OSS는 로컬에서 사용 가능. **Cloud 모드만 차단.**

## Phase 1 권고 (Branch B 시작 시)

- **vectorbt OSS**: 파라미터 robustness (그리드 서치, 인디케이터 스윕)
- **backtrader**: 단일 전략 정밀 검증 (event-driven, idea→live 경로)
- **DuckDB + Parquet**: 데이터레이크 (KR+US 통합 EOD)
- **vectorbt PRO**: 검증 후 단계적 도입 (E5 파킹 로트)

## Phase 2 검토 (본격 라이브)

- **NautilusTrader**: 백테스트와 라이브가 동일 코드 — 라이브 진입 시점에서 학습 가치 출현
- **Lean CLI**: 본격적 production-grade 운용·다자산·옵션 통합 시

## 한국 시장 처리

- 대부분 도구가 한국 시장 △ (가격 데이터 별도 import 필요).
- pykrx + FinanceDataReader + KRX OpenAPI로 EOD/일봉 데이터 확보 → vectorbt/backtrader에 주입.
- 분봉·호가는 합법 소스 불확실 (R1 파킹 로트, 법적 회색지대).

## PRD 작성 시 결정 포인트

- v1에서 사용할 백테스트 엔진 1~2개 선택 (vectorbt + backtrader 권장)
- DuckDB + Parquet 데이터레이크 채택 여부 (SE §2-B 영속 저장과 결합)
- 옵션 데이터 라이선스 (Polygon 유료, OPRA — E2 파킹 로트)
- Lean CLI 한국 데이터 import 검증 (unverified-facts #9)
