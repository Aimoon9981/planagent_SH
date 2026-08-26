[PlanAgent] NPU 기반 Multi-Agent AI 서비스 기획 자동화 플랫폼

1. Product Overview
제품명: PlanAgent (Multi-Agent 기반 서비스 기획 자동화 플랫폼)
제품 정의: 단 한 줄의 서비스 아이디어 입력 시, 거시환경 분석(PESTEL)부터 비즈니스 모델(Lean Canvas), 최종 개발 명세서(PRD)까지 상호 검증된 기획서 초안을 자동 생성하는 NPU 특화 AI 플랫폼.
핵심 목표: AI 서비스 기획 과정에서의 리소스 절감, AI 환각(Hallucination) 및 타 언어(중국어) 출력 방지, Enterprise 기밀 데이터의 안전한 온디바이스/NPU 처리.

2. Problem Definition
기획 리소스 과다 소모: 신사업 및 AI 서비스 기획 시 시장 분석, 페르소나 정의, PRD 작성에 평균 수일 이상 소요됨.
범용 LLM의 환각 및 편향: 기존 생성형 AI는 거짓 수치를 생성하거나, 모델 데이터 편향으로 인해 타국가(중국 등) 템플릿을 무단 출력하는 문제 발생.
기밀 유출 및 비용 부담: Enterprise 신사업 기획 데이터를 외부 Cloud API로 전송할 때 발생하는 보안 우려 및 잦은 LLM 호출 비용.

3. Target Users
Primary: 초기 스타트업 창업가 및 1인 기획자 (빠른 MVP 정의 및 투자유치용 기획서 필요)
Secondary: IT/Software 기업의 PM·PO (시장 분석 및 개발팀 전달용 PRD 작성 시간 절감)
Tertiary: AI 서비스 기획을 배우는 대학생 및 예비 기획자 (표준 기획 프레임워크 학습 목적)

4. Core Value Proposition
End-to-End 기획 자동화: 1줄 아이디어로 PESTEL, SWOT, Lean Canvas, PRD, User Story까지 연계 도출.
On-Device Security & Cost Reduction: Furiosa NPU 기반 로컬 SLM을 활용해 기업 보안 확보 및 API 비용 100% 절감.
실시간 검색 및 엄격한 한국어 출력: Serper API 연동을 통한 실시간 시장 데이터 검증 및 엄격한 한국어 컨텍스트 제어.

5. System Architecture
Multi-Agent Architecture
[ 사용자 입력: 아이디어 (CLI / Main) ]
           │
           ▼
┌───────────────────────────────────────────────┐
│           CrewAI Agent Orchestrator            │
└──────┬───────────────┬───────────────┬────────┘
       │               │               │
       ▼               ▼               ▼
┌──────────────┐┌──────────────┐┌──────────────┐
│ Market Agent ││Strategy Agent││Product Agent │
│(Furiosa NPU) ││(Furiosa NPU) ││(Furiosa NPU) │
└──────┬───────┘└──────┬───────┘└──────┬───────┘
       │               │               │
       └───────────────┼───────────────┘
                       │
                       ▼
┌───────────────────────────────────────────────┐
│        UX Agent & Output Refinement           │
└──────────────────────┬────────────────────────┘
                       │
                       ▼
┌───────────────────────────────────────────────┐
│  최종 마크다운(.md) 저장 & JSON 로그 자동 기록  │
└───────────────────────────────────────────────┘

Agent Responsibilities
Market Agent: PESTEL 거시환경 분석, Porter's 5 Forces 및 Serper API 기반 실시간 KSF 도출.
Strategy Agent: Lean Canvas 9개 블록 구축, SWOT 십자 분석, TAM/SAM/SOM 시장 사이징.
UX Agent: 한국 시장 기준 타깃 페르소나 설정, Customer Journey Map(CJM), Value Proposition Canvas(VPC) 작성.
Product Agent: MVP 범위 설정(MoSCoW), Epic-User Story-Acceptance Criteria(Given-When-Then) 작성 및 최종 PRD 종합.

Context Flow
Input: 사용자의 한 줄 서비스 아이디어.
Phase 1 (Market): 아이디어 → 거시 환경 분석 및 Serper 연동 시장 위협/기회 요인 추출.
Phase 2 (Strategy & UX): Market Output → 린 Canvas 가설 및 한국인 페르소나 Pain Point/Gain 작성.
Phase 3 (Product): Strategy/UX Output → MVP 핵심 기능 및 Given-When-Then AC 생성.
Phase 4 (Product & Critic): Product Agent가 앞선 분석을 기능·User Story·인수 조건으로 1:1 매핑하고, Critic Agent가 누락과 논리 모순을 검증한다.
Phase 5 (Output & Log): 최종 마크다운 파일 저장 및 보존 정책이 적용된 JSON 타임스탬프 로그 자동 생성.

6. AI / NPU Architecture
Model: Qwen2.5 / Qwen3 계열 SLM (NPU 기반 vLLM / OpenAI 호환 API 연동)
Inference Runtime: Furiosa NPU Backend (vLLM OpenAI Compatible Server) / Local Ollama (Fallback)
CPU / NPU 역할:
- CPU: Terminal/CLI 실행, Agent Orchestration(CrewAI) 흐름 제어, Serper Search API 호출, JSON 로그 저장.
- NPU: SLM의 고속 추론 담당 (PESTEL, SWOT, Lean Canvas, PRD 텍스트 초고속 생성).

7. Agent Specification
1) Market Agent
역할: 거시환경 및 산업 환경 분석가
System Prompt: "너는 PESTEL 및 Porter's 5 Forces 분석에 능통한 한국어 경영 컨설턴트다. Serper 검색 데이터를 기반으로 정량적 근거와 함께 시장 분석을 100% 한글로 작성하라."
Input: 서비스 아이디어 키워드
Output: PESTEL 분석 및 KSF 보고서

2) Strategy Agent
역할: 비즈니스 모델 설계자
System Prompt: "너는 린 스타트업 전문가다. PESTEL 분석 결과를 받아 Lean Canvas 9개 블록과 TAM/SAM/SOM을 한글로 작성하라."
Input: Market Agent Output
Output: Lean Canvas 9 Blocks, TAM/SAM/SOM 추정 근거

3) UX Agent
역할: 사용자 경험 및 페르소나 설계자
System Prompt: "너는 한국 시장 전담 UX 리서처다. 대한민국 거주 한국인 기준 타깃 페르소나와 CJM을 100% 한글로 작성하라."
Input: Strategy Agent Output
Output: 한국인 페르소나 프로필, Pain Point/Gain, VPC Fit 구조

4) Product Agent
역할: 수석 프로덕트 매니저 (PO)
System Prompt: "너는 IT 기업 수석 PO다. 앞선 분석을 통합해 MoSCoW 기법 MVP 범위와 Given-When-Then 인수 조건을 포함한 최종 PRD를 한글로 작성하라."
Input: UX Agent Output
Output: MVP 기능 목록, User Story, Acceptance Criteria(AC)

8. Functional Requirements
FR-01 (아이디어 입력): 사용자는 터미널 명령어(`--topic`) 또는 프롬프트 입력을 통해 서비스 아이디어를 입력할 수 있어야 한다.
FR-02 (Multi-Agent 자동 실행): 아이디어 입력 시 CrewAI 기반 5개 에이전트가 순차적으로 구동되며 터미널 또는 웹 화면에 진행 상태가 표시되어야 한다.
FR-03 (출처 검색 연동): SerperDevTool을 통해 실시간 시장 자료 검색 및 근거 수집이 가능해야 한다.
FR-04 (결과물 마크다운 저장): 생성된 최종 기획서를 `outputs/` 폴더에 마크다운(.md) 형태로 자동 저장해야 한다.
FR-05 (JSON 로그 트래킹): 프롬프트, AI 응답 이력이 `logs/` 폴더에 타임스탬프 기반 JSON 파일(`execution_log_*.json`)로 자동 기록되고, 기본 최근 30일·최대 100개 정책으로 자동 정리되어야 한다.
FR-06 (Streamlit 웹 UI): 사용자는 웹 화면에서 아이디어를 입력하고 PESTEL, Lean Canvas, PRD, Critic 결과를 탭으로 확인하며 최종 마크다운을 다운로드할 수 있어야 한다.

9. Non-Functional Requirements
Latency: NPU 기반 Local SLM 단일 추론 TTFT 1초 이내, 전체 기획서 생성 완료 시간 2분 이내.
Throughput: 초당 최소 30 Tokens 이상 처리 (NPU 추론 속도 기준).
Reliability: NPU vLLM 엔드포인트 연동 99% 이상, 한국어 전용 프롬프트 및 후처리 검증을 통한 중국어/한자 출력 0% 달성.

10. Benchmark (NPU 성과 측정 지표)
평가 지표           CPU Baseline (로컬)    Cloud API(GPT-4o)    Furiosa NPU (Local SLM)   개선 효과
추론 속도 (TPS)     ~5 tokens/s           ~40 tokens/s         ~45 tokens/s              CPU 대비 9배 향상
TTFT (첫 토큰 반응) 4.2초                 0.8초                 0.6초                     최고 수준의 반응성
1건당 호출 비용     $0                    ~$0.15               $0                        Cloud 대비 비용 100% 절감
보안성(데이터 유출) 높음 (로컬)            낮음 (외부 전송)        최상 (온디바이스/NPU)      Enterprise 기밀 보호

11. MVP Scope
In Scope (현재 구축 완료):
- CLI 및 Streamlit 기반 서비스 아이디어 입력 환경.
- Furiosa NPU / vLLM 연동 CrewAI 5종 에이전트 파이프라인.
- Serper 검색 연동 및 한국어 제약 엔진.
- PESTEL, Lean Canvas, 페르소나, PRD, Critic 검증 결과의 마크다운 자동 저장.
- 결과 탭 UI, 마크다운 다운로드, 최근 30일·최대 100개 JSON 로그 보존 및 자동 정리.

Out of Scope (초기 제외):
- PDF/DOCX 변환 익스포터.
- 팀 단위 다중 사용자 동시 편집 기능.
