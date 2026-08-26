# PlanAgent Master PRD

## 목적

서비스 아이디어 한 줄을 바탕으로 시장 분석부터 개발용 PRD까지 연결된 초안을 자동 생성한다.

## 핵심 사용자

초기 스타트업 창업자, IT 서비스 PM/PO, 에이전시 기획자.

## Multi-Agent 파이프라인

1. Market Research Agent: PESTEL, Porter 5 Forces, SWOT
2. Strategy Agent: Lean Canvas, 가치 제안, 경쟁 우위
3. UX/Customer Agent: 페르소나, Customer Journey, 사용자 요구사항
4. Product Agent: MVP, User Story, Given-When-Then Acceptance Criteria, PRD

## MVP 범위

- 서비스 아이디어 입력
- 4개 에이전트의 순차 분석
- 앞선 결과를 다음 에이전트의 context로 전달
- 한글 PRD 생성
- `outputs/최종기획서.md` 저장

## 검증 원칙

- 확인되지 않은 정량 데이터는 사실로 단정하지 않고 검증 필요 항목으로 표시한다.
- PESTEL과 전략 분석의 결과가 UX와 PRD에 연결되어야 한다.
- 실제 의사결정 전에는 생성 결과와 출처를 사람이 검토한다.

## 향후 확장

- 웹 검색 및 출처 추적
- Critic Agent 기반 논리 검증
- AI 활용 로그와 수정 이력
- PDF, DOCX, PPTX export
- RAG 및 기업용 온프레미스 모델 지원
