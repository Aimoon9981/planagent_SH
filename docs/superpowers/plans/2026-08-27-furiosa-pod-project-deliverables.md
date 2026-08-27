# Furiosa NPU POD 프로젝트 제출물 제작 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Furiosa NPU POD 기반 멀티 에이전트 서비스 기획 자동화 플랫폼의 4~6쪽 보고서, 아키텍처 다이어그램, 30초 시연 영상 가이드, 15~20쪽 발표 자료를 완성한다.

**Architecture:** 코드와 실제 로그를 사실 근거로 정리하고, 보고서의 핵심 메시지를 다이어그램과 발표 슬라이드에 재사용한다. 보고서는 제공된 DOCX 템플릿을 유지하며, 시연 영상은 민감 정보가 없는 Streamlit 화면과 시간 로그만 촬영한다.

**Tech Stack:** Python, python-docx, Mermaid, Streamlit, Furiosa NPU POD, PowerPoint/PPTX

**Spec:** `docs/superpowers/specs/2026-08-27-furiosa-pod-project-deliverables-design.md`

## Global Constraints

- 보고서는 4~6쪽으로 작성한다.
- 템플릿의 글꼴, 크기, 제목 번호 형식을 유지한다.
- 검증되지 않은 시장 수치, 외부 출처, 모델이 임의 생성한 통계를 사실처럼 사용하지 않는다.
- 보고서, 영상, PPTX에서 개인키·토큰·SSH 주소·포트를 노출하지 않는다.
- 작성자 정보는 박성휘팀, 박성휘, 20221612, tjdgnl0000@gmail.com으로 사용한다.

---

### Task 1: 실제 구현 근거와 AI 활용 기록 정리

**Files:**
- Read: `pod/app/tasks.py`, `pod/app/crew.py`, `pod/app/agents.py`, `pod/streamlit_app.py`, `pod/app/logging_utils.py`
- Create: `docs/report_sources/furiosa-pod-evidence.md`

**Consumes:** POD 코드와 `pod/logs/execution_log_*.json`의 실제 실행 기록

**Produces:** 보고서와 PPT에서 공통으로 쓸 사실 근거, AI 활용 부록 표, 성능 측정 항목

- [ ] **Step 1: 병렬 실행 근거를 기록한다**

  `pod/app/tasks.py`에서 Strategy와 UX Task의 `async_execution=True` 설정, Product Task의 의존 관계를 확인한다.

- [ ] **Step 2: FAST 모드 근거를 기록한다**

  `pod/app/crew.py`, `pod/app/agents.py`, `pod/streamlit_app.py`에서 Critic 생략, 출력 토큰 1,500 제한, UI 토글을 확인한다.

- [ ] **Step 3: 시간 로그 근거를 기록한다**

  `pod/app/logging_utils.py`의 `started_at`, `finished_at`, `elapsed_seconds`, `task_elapsed_seconds` 필드를 표로 정리한다.

- [ ] **Step 4: AI 활용 부록 표를 작성한다**

  표의 열은 `활용 단계`, `입력 프롬프트 요약`, `AI 초안·응답`, `박성휘의 수정·검증`으로 구성한다. 행은 `시장 분석`, `전략·UX 분석`, `PRD 생성`, `결과 정제`, `NPU 성능 최적화`로 작성한다.

### Task 2: 아키텍처 다이어그램 제작

**Files:**
- Create: `docs/report_sources/furiosa-pod-architecture.mmd`
- Create: `docs/report_sources/furiosa-pod-architecture.png`

**Consumes:** Task 1의 실제 구현 근거

**Produces:** 보고서와 PPTX에 공통으로 삽입할 구조 그림

- [ ] **Step 1: 외부 연결 흐름을 그린다**

  `VS Code/로컬 PC → Streamlit → SSH 터널 → Furiosa NPU POD → Qwen3-8B` 경로를 표시한다.

- [ ] **Step 2: 내부 에이전트 흐름을 그린다**

  `Market → {Strategy, UX 병렬} → Product → Critic(정밀 모드)` 흐름과 `FAST 모드에서는 Critic 생략`을 표시한다.

- [ ] **Step 3: 민감 정보를 점검한다**

  그림에 서버 주소, SSH 포트, API 키, 토큰, 개인키 파일명을 넣지 않는다.

### Task 3: 템플릿 기반 보고서 DOCX 작성

**Files:**
- Read: `C:\Users\HALLYM\Downloads\한림대학교_퓨리오사AI_NPU로 끝내는 멀티모달프로젝트_보고서(양식)_v1.docx`
- Create: `deliverables/박성휘팀_Furiosa_NPU_POD_프로젝트보고서.docx`

**Consumes:** Task 1의 근거 문서와 Task 2의 다이어그램

**Produces:** 4~6쪽 최종 보고서 DOCX

- [ ] **Step 1: 표지·작성자 정보를 채운다**

  제목은 `Furiosa NPU POD 기반 멀티 에이전트 서비스 기획 자동화 플랫폼`으로 사용하고, 팀명·이름·학번·이메일을 템플릿의 작성자 영역에 반영한다.

- [ ] **Step 2: 본문을 다섯 절로 작성한다**

  `1. 프로젝트 개요`, `2. 시스템 구조`, `3. 기획 기능과 PRD`, `4. NPU 성능 최적화`, `5. 결과와 향후 계획` 순서로 작성한다.

- [ ] **Step 3: 부록을 작성한다**

  AI 활용 기록 표와 생성 시간 로그 JSON의 필드 설명을 넣는다.

- [ ] **Step 4: 렌더링 검수한다**

  DOCX를 PDF와 페이지 이미지로 렌더링해 4~6쪽, 표·그림·한글 글꼴·페이지 나눔을 확인한다. 렌더링 도구가 없으면 구조 검수 결과와 제한을 기록한다.

### Task 4: 30초 시연 영상 촬영 가이드 작성

**Files:**
- Create: `deliverables/시연영상_촬영가이드.md`

**Consumes:** 완성된 Streamlit UI와 시간 로그 기능

**Produces:** 초보자도 그대로 따라 촬영할 수 있는 30초 영상 대본·체크리스트

- [ ] **Step 1: 촬영 장면을 시간 순서로 작성한다**

  `0~5초: 제목 화면`, `5~12초: 주제와 FAST 모드 선택`, `12~22초: 생성 완료와 결과 탭`, `22~30초: 생성 시간과 JSON 로그` 순서로 작성한다.

- [ ] **Step 2: 민감 정보 가림 규칙을 작성한다**

  터미널의 SSH 주소, 포트, 토큰, 키 파일 경로를 닫거나 흐리게 처리하도록 명시한다.

### Task 5: 발표용 PPTX 제작

**Files:**
- Create: `deliverables/박성휘팀_Furiosa_NPU_POD_발표자료.pptx`

**Consumes:** 보고서, 아키텍처 그림, 시연 영상 가이드

**Produces:** 15~20쪽 발표용 슬라이드

- [ ] **Step 1: 16쪽 슬라이드 구조를 작성한다**

  `표지`, `문제`, `목표`, `전체 구조`, `POD 연결`, `에이전트 흐름`, `병렬 실행`, `FAST 모드`, `PRD/VPC`, `MoSCoW`, `User Story·AC`, `시간 로그`, `실행 결과`, `데모`, `한계`, `향후 계획` 순서로 구성한다.

- [ ] **Step 2: 보고서와 동일한 근거로 내용을 작성한다**

  실제 코드·로그 외의 성능 수치와 외부 시장 통계는 넣지 않는다.

- [ ] **Step 3: PPTX 렌더링 검수한다**

  슬라이드 이미지 렌더링으로 글자 겹침, 잘림, 작은 글자, 민감 정보 노출을 확인한다.

### Task 6: 최종 제출물 검수

**Files:**
- Read: `deliverables/박성휘팀_Furiosa_NPU_POD_프로젝트보고서.docx`
- Read: `deliverables/박성휘팀_Furiosa_NPU_POD_발표자료.pptx`
- Read: `deliverables/시연영상_촬영가이드.md`

**Consumes:** Task 3~5 결과물

**Produces:** 제출 체크리스트

- [ ] **Step 1: 보고서 분량과 템플릿 준수를 확인한다**

  보고서가 4~6쪽인지, 템플릿 주의사항 문구가 삭제되었는지 확인한다.

- [ ] **Step 2: 시연 영상 준비 상태를 확인한다**

  촬영 가이드의 네 장면을 모두 촬영했는지와 민감 정보가 노출되지 않았는지 확인한다.

- [ ] **Step 3: 제출 파일을 확인한다**

  DOCX, 영상 파일, PPTX가 모두 준비됐는지 확인한다.
