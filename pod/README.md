# PlanAgent - Furiosa NPU POD 버전

이 폴더는 기존 인터넷 Furiosa API 버전과 분리된 **NPU POD 전용 실행 폴더**입니다.

## 처음 한 번만 설정

POD 안에서 이 폴더로 이동한 뒤 실행합니다.

```bash
cd pod
pip install -r requirements.txt
cp .env.example .env
```

`.env` 파일은 기본값 그대로 두면 됩니다.

```env
FURIOSA_RUNTIME=pod
FURIOSA_BASE_URL=http://127.0.0.1:8000/v1
PLANAGENT_MODEL=EMPTY
FURIOSA_SERVE_MODEL=furiosa-ai/Qwen3-32B-FP8
```

## 실행 순서

터미널 1에서 NPU 서버를 먼저 켭니다.

```bash
./start_furiosa_server.sh
```

서버가 켜진 뒤 터미널 2에서 웹 화면을 켭니다.

```bash
streamlit run streamlit_app.py
```

웹 브라우저에서 `http://localhost:8501`을 엽니다.

## 서버가 켜졌는지 확인

다음 주소가 열리면 정상입니다.

```text
http://127.0.0.1:8000/v1/models
```

기획서 생성 버튼을 눌렀을 때 서버가 꺼져 있으면, 화면에 다시 서버를 켜라는 안내가 표시됩니다.

## 다른 컴퓨터에서 POD에 접속하는 경우

앱이 POD 밖에서 실행된다면 `.env`의 주소만 POD 주소로 바꿉니다.

```env
FURIOSA_BASE_URL=http://POD의주소:8000/v1
```

이 경우 POD의 8000번 포트가 외부에 열려 있거나 포트 포워딩이 설정되어 있어야 합니다.

## 발표용 Cloud 자동 전환

POD 서버에 연결하지 못하면 `FURIOSA_CLOUD_API_KEY` 또는 기존 `FURIOSA_API_KEY`가 설정된 Furiosa Cloud를 먼저 사용합니다.
Furiosa Cloud도 사용할 수 없으면 `OPENAI_API_KEY`가 설정된 OpenAI API를 사용합니다. ChatGPT 웹의 무료 계정은 외부 API 키를 제공하지 않으므로, OpenAI 전환에는 별도의 API 키와 사용 가능 크레딧이 필요합니다.
