# PlanAgent

서비스 아이디어 한 줄을 입력하면 전문 에이전트들이 순차적으로 시장 분석, 비즈니스 전략, UX 정의, PRD 작성을 수행하는 CrewAI 프로젝트입니다.

## 구조

- `app/agents.py`: 시장분석가, 전략가, UX 기획자, PO 에이전트
- `app/agents.py`: `SERPER_API_KEY`가 있으면 시장분석가에 `SerperDevTool` 검색 도구 연결
- `app/tasks.py`: PESTEL -> Lean Canvas -> Persona -> PRD 작업 흐름
- `app/crew.py`: 순차 실행 Crew 구성
- `app/translation.py`: 중국어 감지 및 한국어 번역 후처리
- `app/config.py`: Ollama 모델, 주제, 결과 경로 설정
- `streamlit_app.py`: 아이디어 입력과 Agent 결과 탭을 제공하는 웹 UI
- `docs/00_MASTER_PRD.md`: PlanAgent 제품 요구사항과 검증 원칙
- `outputs/`: 생성된 기획서 저장 위치
- `tests/`: 구조 및 기본 동작 테스트

제품 요구사항과 실행 기준은 프로젝트 내부의 `docs/00_MASTER_PRD.md`에 보관됩니다.

## 현재 기획 주제

실행하면 먼저 아이디어를 입력받고, 입력한 아이디어를 주제로 기획서를 생성합니다. 모든 에이전트 결과와 최종 PRD는 한국어로 작성하도록 지시되며, 결과에 중국어가 포함되면 저장 전에 자동으로 한국어 번역을 시도합니다.

### 방법 1: 실행 후 입력

```powershell
python main.py
기획할 서비스 아이디어를 입력하세요: 개인 맞춤형 여행 일정 추천 서비스
```

### 방법 2: 명령어로 바로 전달

```powershell
python main.py --topic "개인 맞춤형 여행 일정 추천 서비스"
```

### 방법 3: `.env`에서 기본값 변경

`.env.example`을 복사해 만든 `.env` 파일의 `PLANAGENT_TOPIC` 값을 수정합니다.

```text
PLANAGENT_TOPIC=개인 맞춤형 여행 일정 추천 서비스
```

`--topic`을 지정하면 입력을 기다리지 않고 해당 주제로 바로 실행됩니다. 주제를 입력하지 않고 Enter만 누르면 다시 입력을 요청합니다.

## 검색 도구 설정

실시간 시장 조사를 사용하려면 `.env`에 Serper API 키를 입력합니다. 설정되면 `market_analyst`가 Serper 검색 도구를 사용하고, 키가 비어 있으면 검색 도구 없이 기본 분석을 수행합니다.

```text
SERPER_API_KEY=여기에_Serper_API_키_입력
```

## 실행

```powershell
cd planagent
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python main.py
```

## Streamlit 웹 UI

```powershell
streamlit run streamlit_app.py
```

브라우저에서 `http://localhost:8501`을 열고 서비스 아이디어를 입력하면 `PESTEL`, `Lean Canvas`, `PRD` 탭에서 결과를 확인할 수 있습니다.

Ollama가 실행 중이고 `qwen2.5` 모델이 준비되어 있어야 합니다. 다른 모델이나 주제는 `.env` 또는 `--topic`으로 변경할 수 있습니다.

```powershell
python -m pytest
```
