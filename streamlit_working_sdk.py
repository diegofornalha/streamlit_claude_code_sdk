#!/usr/bin/env python3.11
"""
🤖 Streamlit com Claude - Versão que Funciona
Baseado no aprendizado dos erros anteriores
"""

import streamlit as st
import sys
SDK_PATH = "/Users/2a/.claude/claude-code-sdk-python/src"
sys.path.insert(0, SDK_PATH)

import requests
import json
from datetime import datetime

# Configuração da página
st.set_page_config(
    page_title="🤖 Claude Chat",
    page_icon="🤖",
    layout="wide"
)

# CSS customizado
st.markdown("""
<style>
    .stApp { background: white; }
    .chat-message {
        padding: 15px;
        margin: 10px 0;
        border-radius: 15px;
    }
</style>
""", unsafe_allow_html=True)

# URL do backend
BACKEND_URL = "http://localhost:8003"

def init_session_state():
    """Inicializa estado da sessão"""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "session_id" not in st.session_state:
        st.session_state.session_id = None

def send_message_to_backend(message: str, session_id: str = None) -> dict:
    """Envia mensagem para o backend e recebe resposta"""
    try:
        payload = {
            "messages": [{"role": "user", "content": message}]
        }
        if session_id:
            payload["session_id"] = session_id

        response = requests.post(
            f"{BACKEND_URL}/api/chat",
            json=payload,
            timeout=30
        )

        if response.status_code == 200:
            return response.json()
        else:
            return {"error": f"Erro {response.status_code}: {response.text}"}

    except requests.exceptions.ConnectionError:
        return {"error": "❌ Backend não está rodando. Execute: python3.11 chat_backend_sdk.py"}
    except requests.exceptions.Timeout:
        return {"error": "⏱️ Timeout na resposta"}
    except Exception as e:
        return {"error": f"❌ Erro: {str(e)}"}

def main():
    init_session_state()

    # Layout principal
    col1, col_chat, col2 = st.columns([1, 4, 1])

    with col_chat:
        # Container do chat
        chat_container = st.container(height=500)

        with chat_container:
            # Mensagem inicial
            if not st.session_state.messages:
                with st.chat_message("assistant"):
                    st.markdown("""👋 Olá! Sou o Claude com memória persistente.

**Me conte seu nome** e vou lembrar durante toda nossa conversa!

Como posso ajudar?""")

            # Exibe histórico
            for msg in st.session_state.messages:
                with st.chat_message(msg["role"]):
                    st.markdown(msg["content"])

        # Input do usuário
        if prompt := st.chat_input("Digite sua mensagem..."):
            # Adiciona mensagem do usuário
            st.session_state.messages.append({"role": "user", "content": prompt})

            # Mostra mensagem do usuário
            with chat_container:
                with st.chat_message("user"):
                    st.markdown(prompt)

                # Processa resposta via backend
                with st.chat_message("assistant"):
                    with st.spinner("Processando..."):
                        # Envia para backend
                        result = send_message_to_backend(prompt, st.session_state.session_id)

                        if "error" in result:
                            response = result["error"]
                            st.error(response)
                        else:
                            response = result.get("response", "Sem resposta")
                            st.session_state.session_id = result.get("session_id")
                            st.markdown(response)

            # Adiciona resposta ao histórico
            st.session_state.messages.append({"role": "assistant", "content": response})
            st.rerun()


if __name__ == "__main__":
    main()