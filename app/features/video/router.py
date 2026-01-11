"""
Video streaming endpoint - proxies remote video streams.

API Endpoints:
    GET /api/video/stream
"""

import logging

import httpx
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import StreamingResponse

from app.features.video.service import VideoService, HEADERS_TO_FORWARD

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/video", tags=["video"])


@router.get("/stream")
async def stream_video(request: Request, url: str):
    """
    Stream a remote video through the server.
    
    Supports Range headers for seeking/scrubbing.
    
    Query Parameters:
        url: URL to the remote video file

    Returns:
        StreamingResponse: Video stream
    """
    if not url:
        raise HTTPException(status_code=400, detail="Missing 'url' query parameter")
    
    if not VideoService.is_safe_url(url):
        raise HTTPException(status_code=400, detail="Invalid or unsafe URL")
    
    logger.info(f"Streaming remote video: {url}")
    
    range_header = request.headers.get("range")
    
    headers = {
        "User-Agent": "ChrisVideoVisualizer/1.0",
    }
    if range_header:
        headers["Range"] = range_header
    
    async def stream_generator():
        async with httpx.AsyncClient() as client:
            async with client.stream("GET", url, headers=headers, timeout=30.0) as response:
                if response.status_code >= 400:
                    raise HTTPException(
                        status_code=response.status_code,
                        detail=f"Remote server responded with status {response.status_code}"
                    )
                
                async for chunk in response.aiter_bytes(chunk_size=65536):
                    yield chunk
    
    async with httpx.AsyncClient() as client:
        try:
            async with client.stream("GET", url, headers=headers, timeout=30.0) as response:
                if response.status_code >= 400:
                    logger.error(f"Remote server responded with status {response.status_code}")
                    raise HTTPException(
                        status_code=response.status_code,
                        detail=f"Remote server responded with status {response.status_code}"
                    )
                
                response_headers = {}
                for header in HEADERS_TO_FORWARD:
                    value = response.headers.get(header)
                    if value:
                        response_headers[header] = value
                
                if "content-type" not in response_headers:
                    response_headers["content-type"] = "video/mp4"
                
                status_code = response.status_code
                
        except httpx.RequestError as e:
            logger.error(f"Failed to fetch remote video: {e}")
            raise HTTPException(status_code=502, detail="Failed to fetch remote video")
    
    return StreamingResponse(
        stream_generator(),
        status_code=status_code,
        headers=response_headers,
        media_type=response_headers.get("content-type", "video/mp4")
    )
