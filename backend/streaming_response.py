"""

Module này cung cấp khả năng STREAMING câu trả lời theo kiểu SSE (Server-Sent Events),
giúp client nhận được dữ liệu theo dạng từng chunk trong khi LLM đang sinh câu trả lời.
"""
import json
import asyncio
from typing import AsyncGenerator, Dict, Any

class StreamingChatResponse:
    """
    Lớp xử lý streaming cho chatbot.

    Cơ chế streaming gồm 3 bước chính:
        1. Gửi trạng thái khởi động ("start")
        2. Xử lý FAQ → search → build prompt song song
        3. Streaming từng phần câu trả lời (chunk) từ LLM
    """    
    @staticmethod
    async def stream_chat_response(
        rag_service,
        question: str,
        history=None,
        user_context=None
    ) -> AsyncGenerator[str, None]:
        """
        Tạo luồng dữ liệu SSE (Server-Sent Events) để trả lời dạng streaming.

        Client sẽ nhận các sự kiện SSE dạng:
            data: {...}\n\n

        Các loại event:
            - start
            - status
            - chunk
            - answer
            - end
            - error

        Args:
            rag_service: service RAG xử lý embedding, search, generation
            question (str): câu hỏi người dùng
            history (list | None): lịch sử hội thoại (nếu có)
            user_context (dict | None): thông tin user (user_id, session_id...)

        Yields:
            AsyncGenerator[str]: từng sự kiện SSE gửi về client
        """
        try:
            yield f"data: {json.dumps({'type': 'start', 'message': 'Processing...'})}\n\n"
            
            from cache import cache_manager
            user_id = user_context.get("user_id", "anonymous") if user_context else "anonymous"
            
            faq_answer = await cache_manager.get_faq_answer(question, user_id)
            if faq_answer:
                yield f"data: {json.dumps({'type': 'answer', 'content': faq_answer, 'source': 'faq'})}\n\n"
                yield f"data: {json.dumps({'type': 'end'})}\n\n"
                return
            
            yield f"data: {json.dumps({'type': 'status', 'message': 'Searching knowledge base...'})}\n\n"
            
            embedding_task = asyncio.create_task(
                rag_service._get_embedding_cached(question)
            )
            
            embedding = await embedding_task
            if not embedding:
                yield f"data: {json.dumps({'type': 'error', 'message': 'Failed to process question'})}\n\n"
                return
                
            cached_results = await cache_manager.get_search_results(question, "", user_id)
            if cached_results:
                results = cached_results
            else:
                results = await rag_service.progressive_search(question, embedding, [])
                if results:
                    await cache_manager.set_search_results(question, "", results, user_id)
            if not results:
                fallback_msg = (
                    "Dạ, câu hỏi này hiện không nằm trong phạm vi hỗ trợ. "
                    "Anh/chị vui lòng gọi (+84) 931.101.101 để được tư vấn nhé!"
                )
                yield f"data: {json.dumps({'type': 'answer', 'content': fallback_msg, 'source': 'fallback'})}\n\n"
                yield f"data: {json.dumps({'type': 'end'})}\n\n"
                return
            
            yield f"data: {json.dumps({'type': 'status', 'message': 'Generating response...'})}\n\n"
            
            context_texts = [r.properties.get("text", "") for r in results]
            prompt = await rag_service.build_prompt(question, context_texts, history)
            
            async for chunk in rag_service._stream_generate_answer(prompt):
                if chunk:
                    yield f"data: {json.dumps({'type': 'chunk', 'content': chunk})}\n\n"
            
            yield f"data: {json.dumps({'type': 'end', 'source': 'rag', 'context_count': len(context_texts)})}\n\n"
            
        except Exception as e:
            yield f"data: {json.dumps({'type': 'error', 'message': str(e)})}\n\n"