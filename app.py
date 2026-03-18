import streamlit as st
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, AIMessage
import os
from dotenv import load_dotenv

# Configurar página
st.set_page_config(
    page_title="Chat IA",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Carregar variáveis de ambiente
load_dotenv()

# CSS personalizado para interface bonita
st.markdown("""
<style>
    /* Cores e fontes */
    :root {
        --primary-color: #6366f1;
        --secondary-color: #ec4899;
        --bg-color: #0f172a;
        --card-bg: #1e293b;
    }
    
    /* Estilização da interface */
    .main {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
    }
    
    /* Mensagens do chat */
    .chat-message {
        padding: 1.5rem;
        border-radius: 0.75rem;
        margin-bottom: 1rem;
        display: flex;
        gap: 1rem;
        animation: slideIn 0.3s ease-in-out;
    }
    
    @keyframes slideIn {
        from {
            opacity: 0;
            transform: translateY(10px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    .user-message {
        background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
        margin-left: auto;
        max-width: 80%;
        border-radius: 1.5rem 0.75rem 0.75rem 1.5rem;
    }
    
    .assistant-message {
        background: linear-gradient(135deg, #1e293b 0%, #334155 100%);
        border: 1px solid #475569;
        max-width: 80%;
        border-radius: 0.75rem 1.5rem 1.5rem 0.75rem;
    }
    
    .message-avatar {
        font-size: 1.5rem;
        display: flex;
        align-items: center;
    }
    
    .message-content {
        flex: 1;
        color: white;
        line-height: 1.6;
    }
    
    /* Input area */
    .input-container {
        position: fixed;
        bottom: 0;
        left: 0;
        right: 0;
        background: linear-gradient(to top, #0f172a, rgba(15, 23, 42, 0.95));
        padding: 1.5rem;
        border-top: 1px solid #334155;
        z-index: 100;
    }
    
    /* Header */
    .header {
        text-align: center;
        margin-bottom: 2rem;
        padding: 2rem 0;
        background: linear-gradient(135deg, #6366f1 0%, #ec4899 100%);
        border-radius: 1rem;
        color: white;
    }
    
    .header h1 {
        margin: 0;
        font-size: 2.5rem;
        font-weight: 800;
    }
    
    .header p {
        margin: 0.5rem 0 0 0;
        opacity: 0.9;
        font-size: 1rem;
    }
</style>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.markdown("### ⚙️ Configurações")
    
    # Seletor de modelo
    model_name = st.selectbox(
        "Modelo IA",
        ["llama-3.3-70b-versatile", "llama-3.1-8b-instant", "gemma-2-9b-it"],
        help="Selecione o modelo Groq"
    )
    
    # Temperatura
    temperature = st.slider(
        "Criatividade",
        min_value=0.0,
        max_value=1.0,
        value=0.7,
        step=0.1,
        help="Mais alto = respostas mais criativas"
    )
    
    # Max tokens
    max_tokens = st.slider(
        "Tamanho máx. resposta",
        min_value=256,
        max_value=2048,
        value=1024,
        step=256
    )
    
    st.divider()
    
    # Botão limpar histórico
    if st.button("🗑️ Limpar Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()
    
    st.divider()
    
    # Info
    st.markdown("### ℹ️ Sobre")
    st.markdown("""
    **Chat IA com Groq**
    
    Powered by:
    - 🦜 LangChain
    - ⚡ Groq API
    - 🎈 Streamlit
    """)

# Header principal
st.markdown("""
<div class="header">
    <h1>🤖 Chat IA</h1>
    <p>Converse com inteligência artificial em tempo real</p>
</div>
""", unsafe_allow_html=True)

# Inicializar session state
if "messages" not in st.session_state:
    st.session_state.messages = []

if "api_key" not in st.session_state:
    st.session_state.api_key = os.getenv("GROQ_API_KEY", "")

# Container para o chat
chat_container = st.container()

# Exibir histórico de mensagens
with chat_container:
    for message in st.session_state.messages:
        if isinstance(message, HumanMessage):
            st.markdown(f"""
            <div class="chat-message user-message">
                <div class="message-avatar">👤</div>
                <div class="message-content">{message.content}</div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="chat-message assistant-message">
                <div class="message-avatar">🤖</div>
                <div class="message-content">{message.content}</div>
            </div>
            """, unsafe_allow_html=True)

# Espaço para não sobrepor o input
st.markdown("<br>" * 5, unsafe_allow_html=True)

# Input do usuário
with st.container():
    col1, col2 = st.columns([0.85, 0.15])
    
    with col1:
        user_input = st.text_input(
            "Digite sua mensagem...",
            placeholder="Faça uma pergunta ou conte uma história...",
            label_visibility="collapsed",
            key="user_input"
        )
    
    with col2:
        submit_button = st.button("Enviar 📤", use_container_width=True)

# Processar mensagem
if submit_button and user_input:
    try:
        # Validar chave da API
        if not st.session_state.api_key:
            st.error("❌ Chave GROQ_API_KEY não configurada!")
            st.info("Configure a variável de ambiente GROQ_API_KEY no arquivo .env")
        else:
            # Adicionar mensagem do usuário
            st.session_state.messages.append(HumanMessage(content=user_input))
            
            # Criar cliente Groq
            llm = ChatGroq(
                model=model_name,
                temperature=temperature,
                max_tokens=max_tokens,
                api_key=st.session_state.api_key
            )
            
            # Mostrar feedback visual
            with st.spinner("🤔 Pensando..."):
                response = llm.invoke(st.session_state.messages)
            
            # Adicionar resposta
            st.session_state.messages.append(AIMessage(content=response.content))
            
            # Limpar input e recarregar
            st.rerun()
            
    except Exception as e:
        st.error(f"❌ Erro: {str(e)}")
        st.info("Verifique sua chave GROQ_API_KEY e conexão com a internet")
