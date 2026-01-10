"""
이미지 분석 엔드포인트
OpenAI GPT-4 Vision을 사용하여 이미지를 분석합니다.
"""

import base64
from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from typing import Optional

from app.models.schemas import ImageAnalysisResponse
from app.services.llm import get_openai_client
from app.config import get_settings

router = APIRouter(tags=["이미지 분석"])

# 지원되는 이미지 형식
SUPPORTED_FORMATS = {
    "image/jpeg": "jpeg",
    "image/jpg": "jpeg", 
    "image/png": "png",
    "image/gif": "gif",
    "image/webp": "webp"
}


@router.post("/analyze-image", response_model=ImageAnalysisResponse)
async def analyze_image(
    file: UploadFile = File(..., description="분석할 이미지 파일"),
    prompt: Optional[str] = Form(
        default="이 이미지의 내용을 자세히 설명해주세요.",
        description="이미지 분석 프롬프트"
    )
):
    """
    이미지 분석 엔드포인트
    
    업로드된 이미지를 GPT-4 Vision이 분석하여 텍스트로 설명합니다.
    
    지원 형식: JPEG, PNG, GIF, WebP
    
    Args:
        file: 업로드할 이미지 파일
        prompt: 분석 프롬프트 (선택, 기본값: "이 이미지의 내용을 자세히 설명해주세요.")
        
    Returns:
        ImageAnalysisResponse: 이미지 설명 및 파일명
    """
    # 파일 형식 검증
    content_type = file.content_type
    if content_type not in SUPPORTED_FORMATS:
        raise HTTPException(
            status_code=400,
            detail=f"지원되지 않는 이미지 형식입니다. 지원 형식: {', '.join(SUPPORTED_FORMATS.values())}"
        )
    
    try:
        # 이미지 데이터 읽기
        image_data = await file.read()
        
        # 파일 크기 검증 (최대 20MB)
        max_size = 20 * 1024 * 1024  # 20MB
        if len(image_data) > max_size:
            raise HTTPException(
                status_code=400,
                detail="파일 크기가 너무 큽니다. 최대 20MB까지 업로드 가능합니다."
            )
        
        # Base64 인코딩
        base64_image = base64.b64encode(image_data).decode('utf-8')
        
        # OpenAI 클라이언트 가져오기
        client = get_openai_client()
        
        # 분석 프롬프트 구성
        full_prompt = f"{prompt}\n\n이미지 내용을 한국어로 자세하고 명확하게 설명해주세요."
        
        # GPT-4 Vision으로 이미지 분석
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": full_prompt},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:{content_type};base64,{base64_image}"
                            }
                        }
                    ]
                }
            ],
            max_tokens=4096
        )
        
        # 응답 추출
        description = response.choices[0].message.content
        if not description:
            description = "이미지 분석 결과를 생성할 수 없습니다."
        
        return ImageAnalysisResponse(
            description=description,
            filename=file.filename or "unknown"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"이미지 분석 중 오류가 발생했습니다: {str(e)}"
        )


@router.post("/analyze-image-base64")
async def analyze_image_base64(
    image_base64: str = Form(..., description="Base64 인코딩된 이미지"),
    mime_type: str = Form(default="image/jpeg", description="이미지 MIME 타입"),
    prompt: Optional[str] = Form(
        default="이 이미지의 내용을 자세히 설명해주세요.",
        description="이미지 분석 프롬프트"
    )
):
    """
    Base64 이미지 분석 엔드포인트
    
    Base64로 인코딩된 이미지를 분석합니다.
    
    Args:
        image_base64: Base64 인코딩된 이미지 문자열
        mime_type: 이미지 MIME 타입 (기본값: image/jpeg)
        prompt: 분석 프롬프트
        
    Returns:
        이미지 분석 결과
    """
    if mime_type not in SUPPORTED_FORMATS:
        raise HTTPException(
            status_code=400,
            detail=f"지원되지 않는 이미지 형식입니다. 지원 형식: {', '.join(SUPPORTED_FORMATS.values())}"
        )
    
    try:
        # Base64 검증
        try:
            base64.b64decode(image_base64)
        except Exception:
            raise HTTPException(
                status_code=400,
                detail="유효하지 않은 Base64 문자열입니다."
            )
        
        # OpenAI 클라이언트 가져오기
        client = get_openai_client()
        
        # 분석 프롬프트 구성
        full_prompt = f"{prompt}\n\n이미지 내용을 한국어로 자세하고 명확하게 설명해주세요."
        
        # GPT-4 Vision으로 이미지 분석
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": full_prompt},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:{mime_type};base64,{image_base64}"
                            }
                        }
                    ]
                }
            ],
            max_tokens=4096
        )
        
        # 응답 추출
        description = response.choices[0].message.content
        if not description:
            description = "이미지 분석 결과를 생성할 수 없습니다."
        
        return {
            "description": description,
            "mime_type": mime_type
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"이미지 분석 중 오류가 발생했습니다: {str(e)}"
        )
