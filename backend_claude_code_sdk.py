#!/usr/bin/env python3.11
"""
🚀 Chat Backend com Claude Code SDK
Backend FastAPI simples para chat sem API key
"""

import sys
SDK_PATH = "/Users/2a/.claude/claude-code-sdk-python/src"
sys.path.insert(0, SDK_PATH)

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Optional
import uuid
from claude_code_sdk import (
    ClaudeSDKClient,
    ClaudeCodeOptions,
    AssistantMessage,
    TextBlock
)

app = FastAPI(title="Chat Backend SDK")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Models
class Message(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    messages: List[Message]
    session_id: Optional[str] = None

class ChatResponse(BaseModel):
    response: str
    session_id: str

# Armazenamento de sessões
sessions: Dict[str, ClaudeSDKClient] = {}

SYSTEM_PROMPT = """Você é um assistente útil com memória persistente.
Lembre-se sempre do nome do usuário e de todas as informações compartilhadas.
Responda em português brasileiro de forma natural e amigável."""

async def get_or_create_session(session_id: Optional[str] = None) -> tuple[ClaudeSDKClient, str]:
    """Obtém ou cria uma sessão de chat"""
    if not session_id:
        session_id = str(uuid.uuid4())

    if session_id not in sessions:
        options = ClaudeCodeOptions(
            system_prompt=SYSTEM_PROMPT,
            model="opus",
            max_turns=30
        )
        client = ClaudeSDKClient(options)
        await client.connect()
        sessions[session_id] = client
        print(f"✅ Nova sessão criada: {session_id}")

    return sessions[session_id], session_id

@app.post("/api/chat")
async def chat_endpoint(request: ChatRequest) -> ChatResponse:
    """Endpoint principal do chat"""
    try:
        # Obter ou criar sessão
        client, session_id = await get_or_create_session(request.session_id)

        # Pegar última mensagem do usuário
        user_message = request.messages[-1].content if request.messages else ""

        if not user_message:
            raise HTTPException(status_code=400, detail="Mensagem vazia")

        # Enviar para Claude
        await client.query(user_message)

        # Receber resposta
        full_response = ""
        async for message in client.receive_response():
            if isinstance(message, AssistantMessage):
                for block in message.content:
                    if isinstance(block, TextBlock):
                        full_response += block.text

        return ChatResponse(response=full_response, session_id=session_id)

    except Exception as e:
        print(f"❌ Erro no chat: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "sessions_active": len(sessions)
    }

@app.delete("/api/session/{session_id}")
async def delete_session(session_id: str):
    """Encerra uma sessão"""
    if session_id in sessions:
        client = sessions[session_id]
        await client.disconnect()
        del sessions[session_id]
        return {"message": "Sessão encerrada"}
    return {"message": "Sessão não encontrada"}

if __name__ == "__main__":
    import uvicorn
    print("🚀 Iniciando Chat Backend com Claude Code SDK...")
    print("📍 Acesse: http://localhost:8003/docs para ver a documentação")
    uvicorn.run(app, host="0.0.0.0", port=8003)