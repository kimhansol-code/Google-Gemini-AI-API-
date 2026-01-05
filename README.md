# FastAPI + Google Gemini AI 프로젝트

Google Gemini API, LangChain, LangGraph를 활용한 AI 백엔드 서버입니다.

## 기능

- **AI 채팅**: LangGraph 기반 에이전트가 사용자 질문에 답변
- **툴 자동 실행**: 필요시 데이터베이스 검색, 이메일 발송 자동 수행
- **이미지 분석**: Gemini 1.5 Pro의 멀티모달 기능으로 이미지 내용 분석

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

`.env.example` 파일을 `.env`로 복사한 후 값을 설정하세요:

```bash
copy .env.example .env
```

필수 환경변수:
- `GOOGLE_API_KEY`: Google AI Studio에서 발급받은 Gemini API 키
- `SMTP_HOST`: SMTP 서버 주소
- `SMTP_PORT`: SMTP 포트 번호
- `SMTP_USER`: 발신 이메일 주소
- `SMTP_PASSWORD`: 이메일 앱 비밀번호

## 실행 방법

```bash
uvicorn app.main:app --reload
```

서버가 실행되면 http://localhost:8000 에서 접속할 수 있습니다.

## API 엔드포인트

| 메서드 | 경로 | 설명 |
|--------|------|------|
| POST | `/chat` | 텍스트 질의 (툴 자동 실행) |
| POST | `/analyze-image` | 이미지 업로드 및 분석 |
| POST | `/db/add` | ChromaDB에 문서 추가 |

## API 문서

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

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
│   ├── gemini.py        # Gemini 모델 설정
│   ├── graph.py         # LangGraph 순환 그래프
│   └── tools.py         # 커스텀 툴 정의
├── routers/
│   ├── __init__.py
│   ├── chat.py          # 채팅 엔드포인트
│   └── image.py         # 이미지 분석 엔드포인트
└── db/
    ├── __init__.py
    └── chromadb_client.py  # ChromaDB 클라이언트
```

# Google-Gemini-AI-API-
