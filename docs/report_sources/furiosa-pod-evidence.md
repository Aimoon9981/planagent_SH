# Furiosa NPU POD 프로젝트 보고서 근거 정리

## 프로젝트 개요

PlanAgent는 사용자가 한 줄의 서비스 아이디어를 입력하면 시장 분석, 사업 전략, UX, PRD, 검증 결과를 생성하는 멀티 에이전트 기획 자동화 도구다. 웹 화면은 Streamlit으로 제공하며, 추론 요청은 SSH 터널을 통해 Furiosa NPU POD의 Qwen3-8B 모델 서버로 전달한다.

## 실제 구현 근거

| 항목 | 구현 위치 | 보고서 서술 |
|---|---|---|
| NPU POD 연결 | `pod/app/furiosa_pod.py`, `pod/app/config.py` | POD 런타임과 OpenAI 호환 엔드포인트 연결 여부를 확인한다. |
| 멀티 에이전트 | `pod/app/agents.py`, `pod/app/tasks.py` | Market, Strategy, UX, Product, Critic 역할을 분리했다. |
| 분석 병렬 실행 | `pod/app/tasks.py` | Market 분석 뒤 Strategy와 UX에 `async_execution=True`를 적용해 동시에 실행한다. |
| FAST 모드 | `pod/app/crew.py`, `pod/streamlit_app.py` | FAST 모드에서는 Critic을 제외하고 최대 응답 토큰을 1,500으로 제한한다. |
| 결과 정제 | `pod/app/translation.py` | 코드 펜스와 양식 안내문을 정리하고 금지 문자를 점검한다. |
| 시간 로그 | `pod/app/logging_utils.py`, `pod/streamlit_app.py` | 시작·종료·총 시간·모드·작업별 시간을 JSON으로 저장한다. |

## 실제 작업 흐름

1. 사용자가 Streamlit에서 서비스 아이디어와 FAST 모드를 선택한다.
2. Market Agent가 시장·거시환경 분석을 생성한다.
3. Strategy Agent와 UX Agent가 Market 결과를 입력으로 받아 병렬로 실행된다.
4. Product Agent가 앞선 분석을 통합하여 PRD, MoSCoW, User Story, Given-When-Then 인수 조건을 작성한다.
5. 정밀 모드일 때만 Critic Agent가 전체 산출물을 검토한다.
6. 화면에 결과가 표시되고 최종 Markdown과 JSON 실행 로그가 저장된다.

## 시간 로그 필드

| 필드 | 의미 |
|---|---|
| `started_at` | 기획서 생성 시작 시각 |
| `finished_at` | 기획서 생성 종료 시각 |
| `elapsed_seconds` | 사용자가 기다린 전체 생성 시간(초) |
| `mode` | `FAST` 또는 `정밀` |
| `task_elapsed_seconds` | 시장·전략·UX·PRD·Critic 작업별 실행 시간 |

Strategy와 UX는 병렬로 실행되므로 두 작업의 개별 시간 합계가 전체 시간보다 클 수 있다.

## AI 활용 및 본인 수정 기록

| 활용 단계 | 입력 프롬프트·요청 요약 | AI 초안·응답 활용 | 박성휘의 수정·검증 |
|---|---|---|---|
| 시장 분석 | 서비스 아이디어를 대상으로 PESTEL과 Porter 5 Forces 분석 요청 | 시장 기회·위협과 핵심 성공 요인을 초안으로 생성 | 검증되지 않은 수치와 출처는 최종 보고서의 사실 근거에서 제외하도록 기준을 설정 |
| 전략·UX 분석 | Lean Canvas, 페르소나, Pain Point와 VPC Fit 요청 | 전략과 사용자 요구사항 초안 생성 | 한국 시장·한국인 페르소나 조건을 프롬프트에 명시하고 결과를 점검 |
| PRD 생성 | MoSCoW, User Story, Given-When-Then 인수 조건 요청 | 개발 기획서 초안 생성 | PESTEL·페르소나·기능의 1:1 추적성 매핑 요구를 추가 |
| 결과 정제 | 코드 블록과 양식 안내문이 보이지 않도록 개선 요청 | Markdown 결과 정리 방식 제안 | 코드 펜스·대괄호 안내문 제거 함수를 적용하고 화면 표시를 확인 |
| NPU 최적화 | 생성 속도 저하 원인과 개선 방법 분석 요청 | 병렬 실행과 FAST 모드 제안 | Strategy·UX 병렬화, Critic 선택 실행, 토큰 제한, 시간 로그를 실제 코드에 반영 |

## 보고서에서 사용하지 않을 내용

- AI 생성 결과에 포함된 외부 시장 규모, 정확도, 경쟁사 수, 비용 등 검증되지 않은 수치
- 확인되지 않은 기관명·논문명·웹 출처
- 실제로 구현하지 않은 기능 또는 성능 비교 수치
