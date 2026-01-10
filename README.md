<<<<<<< HEAD
# FastAPI + OpenAI ChatGPT 프로젝트

OpenAI ChatGPT, LangChain, LangGraph를 활용한 AI 백엔드 서버입니다.
=======
# FastAPI + OpenAi AI 프로젝트

OpenAi API, LangChain, LangGraph를 활용한 AI 백엔드 서버입니다.
>>>>>>> cc2f880f926e647ea3c3876f6ceabbba6cd02a39

## 기능

- **AI 채팅**: LangGraph 기반 에이전트가 사용자 질문에 답변
- **툴 자동 실행**: 필요시 데이터베이스 검색, 이메일 발송 자동 수행
- **이미지 분석**: GPT-4 Vision으로 이미지 내용 분석

## 설치 방법

```bash
# 가상환경 생성 및 활성화
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# 의존성 설치
pip install -r requirements.txt
```

## 환경변수 설정

`env_example.txt` 파일을 `.env`로 복사한 후 값을 설정하세요:

```bash
copy env_example.txt .env
```

필수 환경변수:
<<<<<<< HEAD
- `OPENAI_API_KEY`: OpenAI에서 발급받은 API 키
=======
- `OpenAi_api_KEY`: Google AI Studio에서 발급받은 Gemini API 키
>>>>>>> cc2f880f926e647ea3c3876f6ceabbba6cd02a39
- `SMTP_HOST`: SMTP 서버 주소
- `SMTP_PORT`: SMTP 포트 번호
- `SMTP_USER`: 발신 이메일 주소
- `SMTP_PASSWORD`: 이메일 앱 비밀번호

## 실행 방법

```bash
uvicorn app.main:app --reload --port 8080
```

서버가 실행되면 http://localhost:8080 에서 접속할 수 있습니다.

## API 엔드포인트

| 메서드 | 경로 | 설명 |
|--------|------|------|
| GET | `/` | API 정보 |
| GET | `/health` | 서버 상태 확인 |
| POST | `/chat` | AI 채팅 (툴 자동 실행) |
| POST | `/analyze-image` | 이미지 업로드 및 분석 |
| POST | `/analyze-image-base64` | Base64 이미지 분석 |
| POST | `/db/add` | 문서 추가 |
| POST | `/db/search` | 문서 검색 |
| GET | `/db/count` | 문서 수 조회 |

## API 문서

- Swagger UI: http://localhost:8080/docs
- ReDoc: http://localhost:8080/redoc

## 프로젝트 구조

```
app/
├── __init__.py
├── main.py              # FastAPI 앱 진입점
├── config.py            # 환경변수 설정 관리
├── models/
│   ├── __init__.py
│   └── schemas.py       # Pydantic 요청/응답 모델
├── services/
│   ├── __init__.py
│   ├── llm.py           # OpenAI 모델 설정
│   ├── graph.py         # LangGraph 순환 그래프
│   └── tools.py         # 커스텀 툴 정의
├── routers/
│   ├── __init__.py
│   ├── chat.py          # 채팅 엔드포인트
│   └── image.py         # 이미지 분석 엔드포인트
└── db/
    ├── __init__.py
    └── chromadb_client.py  # 인메모리 DB 클라이언트
```

## 사용된 기술

- **FastAPI**: 고성능 웹 프레임워크
- **OpenAI GPT-4o-mini**: AI 언어 모델
- **LangChain**: LLM 애플리케이션 프레임워크
- **LangGraph**: 에이전트 워크플로우 관리
- **Pydantic**: 데이터 검증

## 라이선스

MIT License
