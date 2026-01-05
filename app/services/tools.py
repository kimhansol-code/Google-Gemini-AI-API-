"""
커스텀 툴 정의
LangChain 툴로 search_database와 send_email을 구현합니다.
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import List, Optional
from langchain_core.tools import tool

from app.config import settings
from app.db.chromadb_client import get_chromadb_client


@tool
def search_database(query: str, n_results: int = 5) -> str:
    """
    ChromaDB 데이터베이스에서 관련 문서를 검색합니다.
    
    사용자가 정보를 찾거나, 데이터베이스에서 문서를 검색하고 싶을 때 이 툴을 사용하세요.
    
    Args:
        query: 검색할 내용 또는 질문
        n_results: 반환할 최대 결과 수 (기본값: 5)
        
    Returns:
        str: 검색 결과를 포맷팅한 문자열
    """
    try:
        client = get_chromadb_client()
        results = client.search(query=query, n_results=n_results)
        
        if not results:
            return f"'{query}'에 대한 검색 결과가 없습니다."
        
        # 결과를 보기 좋게 포맷팅
        formatted_results = []
        for i, doc in enumerate(results, 1):
            result_text = f"[결과 {i}]\n"
            result_text += f"내용: {doc['content']}\n"
            if doc.get('metadata'):
                result_text += f"메타데이터: {doc['metadata']}\n"
            formatted_results.append(result_text)
        
        return f"'{query}'에 대한 검색 결과 ({len(results)}건):\n\n" + "\n".join(formatted_results)
        
    except Exception as e:
        return f"데이터베이스 검색 중 오류 발생: {str(e)}"


@tool
def send_email(to_email: str, subject: str, body: str) -> str:
    """
    SMTP를 통해 이메일을 발송합니다.
    
    사용자가 이메일을 보내고 싶을 때 이 툴을 사용하세요.
    
    Args:
        to_email: 수신자 이메일 주소
        subject: 이메일 제목
        body: 이메일 본문 내용
        
    Returns:
        str: 발송 결과 메시지
    """
    try:
        # SMTP 설정 확인
        if not settings.smtp_user or not settings.smtp_password:
            return "이메일 발송 실패: SMTP 설정이 완료되지 않았습니다. 환경변수를 확인해주세요."
        
        # 이메일 메시지 생성
        message = MIMEMultipart()
        message["From"] = settings.smtp_user
        message["To"] = to_email
        message["Subject"] = subject
        message.attach(MIMEText(body, "plain", "utf-8"))
        
        # SMTP 서버 연결 및 발송
        with smtplib.SMTP(settings.smtp_host, settings.smtp_port) as server:
            server.starttls()  # TLS 보안 연결
            server.login(settings.smtp_user, settings.smtp_password)
            server.send_message(message)
        
        return f"이메일이 성공적으로 발송되었습니다.\n수신자: {to_email}\n제목: {subject}"
        
    except smtplib.SMTPAuthenticationError:
        return "이메일 발송 실패: SMTP 인증에 실패했습니다. 이메일 계정 정보를 확인해주세요."
    except smtplib.SMTPException as e:
        return f"이메일 발송 실패: SMTP 오류 - {str(e)}"
    except Exception as e:
        return f"이메일 발송 실패: {str(e)}"


def get_tools() -> List:
    """사용 가능한 모든 툴을 반환합니다."""
    return [search_database, send_email]

