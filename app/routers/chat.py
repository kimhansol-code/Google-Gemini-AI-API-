"""
채팅 엔드포인트
LangGraph 에이전트를 사용한 채팅 및 DB 관리 API를 제공합니다.
"""

from fastapi import APIRouter, HTTPException
from typing import Optional
import traceback

from app.models.schemas import (
    ChatRequest, 
    ChatResponse, 
    DocumentAddRequest, 
    DocumentAddResponse,
    SearchRequest
)
from app.services.graph import run_agent
from app.db.chromadb_client import get_chromadb_client

router = APIRouter(tags=["채팅"])


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    AI 채팅 엔드포인트
    
    사용자 메시지를 받아 LangGraph 에이전트가 처리합니다.
    필요시 search_database, send_email 등의 툴을 자동으로 실행합니다.
    
    Args:
        request: 채팅 요청 (message 필드 포함)
        
    Returns:
        ChatResponse: AI 응답 및 실행된 툴 목록
    """
    try:
        print(f"[Chat] Received message: {request.message}")
        result = await run_agent(request.message)
        print(f"[Chat] Result: {result}")
        
        return ChatResponse(
            response=result["response"],
            tool_calls=result["tool_calls"] if result["tool_calls"] else None
        )
    except Exception as e:
        error_detail = traceback.format_exc()
        print(f"[Chat Error] {error_detail}")
        raise HTTPException(
            status_code=500,
            detail=f"채팅 처리 중 오류가 발생했습니다: {str(e)}"
        )


@router.post("/db/add", response_model=DocumentAddResponse)
async def add_document(request: DocumentAddRequest):
    """
    ChromaDB에 문서 추가
    
    텍스트 문서를 벡터 데이터베이스에 저장합니다.
    search_database 툴을 통해 검색할 수 있습니다.
    
    Args:
        request: 문서 추가 요청 (content, metadata 필드)
        
    Returns:
        DocumentAddResponse: 추가 결과 및 문서 ID
    """
    try:
        client = get_chromadb_client()
        doc_id = client.add_document(
            content=request.content,
            metadata=request.metadata
        )
        
        return DocumentAddResponse(
            success=True,
            document_id=doc_id,
            message=f"문서가 성공적으로 추가되었습니다. (ID: {doc_id})"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"문서 추가 중 오류가 발생했습니다: {str(e)}"
        )


@router.post("/db/search")
async def search_documents(request: SearchRequest):
    """
    ChromaDB에서 문서 검색
    
    유사도 기반으로 문서를 검색합니다.
    
    Args:
        request: 검색 요청 (query, n_results 필드)
        
    Returns:
        검색 결과 리스트
    """
    try:
        client = get_chromadb_client()
        results = client.search(
            query=request.query,
            n_results=request.n_results
        )
        
        return {
            "query": request.query,
            "count": len(results),
            "results": results
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"검색 중 오류가 발생했습니다: {str(e)}"
        )


@router.get("/db/count")
async def get_document_count():
    """
    저장된 문서 수 조회
    
    Returns:
        현재 ChromaDB에 저장된 문서 수
    """
    try:
        client = get_chromadb_client()
        count = client.get_collection_count()
        
        return {"count": count}
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"문서 수 조회 중 오류가 발생했습니다: {str(e)}"
        )

