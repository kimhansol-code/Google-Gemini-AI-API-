"""
ChromaDB 클라이언트
벡터 데이터베이스를 관리합니다.

참고: Python 3.14에서는 chromadb가 아직 지원되지 않습니다.
Python 3.12 이하에서 사용하거나, 인메모리 모드로 대체합니다.
"""

from typing import List, Dict, Any, Optional
import uuid

from app.config import settings

# ChromaDB 가용 여부 확인
try:
    import chromadb
    from chromadb.config import Settings as ChromaSettings
    CHROMADB_AVAILABLE = True
except ImportError:
    CHROMADB_AVAILABLE = False
    print("[경고] ChromaDB가 설치되지 않았습니다. 인메모리 모드로 동작합니다.")


class InMemoryDB:
    """ChromaDB를 사용할 수 없을 때 사용하는 간단한 인메모리 저장소"""
    
    def __init__(self):
        self.documents: Dict[str, Dict[str, Any]] = {}
    
    def add(self, doc_id: str, content: str, metadata: Optional[Dict] = None):
        self.documents[doc_id] = {
            "content": content,
            "metadata": metadata or {}
        }
    
    def search(self, query: str, n_results: int = 5) -> List[Dict[str, Any]]:
        """간단한 키워드 기반 검색 (유사도 검색 대체)"""
        results = []
        query_lower = query.lower()
        
        for doc_id, doc in self.documents.items():
            content = doc["content"].lower()
            # 간단한 매칭 점수 계산
            if query_lower in content:
                results.append({
                    "id": doc_id,
                    "content": doc["content"],
                    "metadata": doc["metadata"],
                    "distance": 0.1  # 매칭됨
                })
        
        return results[:n_results]
    
    def delete(self, doc_id: str) -> bool:
        if doc_id in self.documents:
            del self.documents[doc_id]
            return True
        return False
    
    def count(self) -> int:
        return len(self.documents)


class ChromaDBClient:
    """ChromaDB 클라이언트 클래스"""
    
    def __init__(self):
        """ChromaDB 클라이언트를 초기화합니다."""
        if CHROMADB_AVAILABLE:
            self.client = chromadb.PersistentClient(
                path=settings.chroma_persist_directory,
                settings=ChromaSettings(
                    anonymized_telemetry=False
                )
            )
            self.collection = self.client.get_or_create_collection(
                name="documents",
                metadata={"description": "일반 문서 저장소"}
            )
            self._in_memory = False
        else:
            # 인메모리 대체 사용
            self._fallback_db = InMemoryDB()
            self._in_memory = True
    
    def add_document(
        self, 
        content: str, 
        metadata: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        문서를 추가합니다.
        
        Args:
            content: 문서 내용
            metadata: 문서 메타데이터
            
        Returns:
            str: 생성된 문서 ID
        """
        doc_id = str(uuid.uuid4())
        
        if self._in_memory:
            self._fallback_db.add(doc_id, content, metadata)
        else:
            self.collection.add(
                documents=[content],
                metadatas=[metadata or {}],
                ids=[doc_id]
            )
        
        return doc_id
    
    def search(
        self, 
        query: str, 
        n_results: int = 5
    ) -> List[Dict[str, Any]]:
        """
        유사한 문서를 검색합니다.
        
        Args:
            query: 검색 쿼리
            n_results: 반환할 결과 수
            
        Returns:
            List[Dict]: 검색 결과 리스트
        """
        if self._in_memory:
            return self._fallback_db.search(query, n_results)
        
        results = self.collection.query(
            query_texts=[query],
            n_results=n_results
        )
        
        # 결과를 보기 좋게 변환
        documents = []
        if results and results['documents']:
            for i, doc in enumerate(results['documents'][0]):
                documents.append({
                    "id": results['ids'][0][i] if results['ids'] else None,
                    "content": doc,
                    "metadata": results['metadatas'][0][i] if results['metadatas'] else {},
                    "distance": results['distances'][0][i] if results.get('distances') else None
                })
        
        return documents
    
    def delete_document(self, doc_id: str) -> bool:
        """
        문서를 삭제합니다.
        
        Args:
            doc_id: 삭제할 문서 ID
            
        Returns:
            bool: 삭제 성공 여부
        """
        if self._in_memory:
            return self._fallback_db.delete(doc_id)
        
        try:
            self.collection.delete(ids=[doc_id])
            return True
        except Exception:
            return False
    
    def get_collection_count(self) -> int:
        """컬렉션의 문서 수를 반환합니다."""
        if self._in_memory:
            return self._fallback_db.count()
        return self.collection.count()
    
    def is_using_fallback(self) -> bool:
        """인메모리 대체 모드 사용 여부를 반환합니다."""
        return self._in_memory


# 싱글톤 인스턴스
_chromadb_client: Optional[ChromaDBClient] = None


def get_chromadb_client() -> ChromaDBClient:
    """ChromaDB 클라이언트 싱글톤 인스턴스를 반환합니다."""
    global _chromadb_client
    if _chromadb_client is None:
        _chromadb_client = ChromaDBClient()
    return _chromadb_client
