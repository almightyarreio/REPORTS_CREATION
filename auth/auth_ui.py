"""
Interface Streamlit para autenticação (Login e Registro)
"""
import streamlit as st
from auth.login import authenticate_user
from auth.register import create_user, user_exists


def login_page():
    """Renderiza a página de login"""
    st.markdown("## 🔐 Login")
    
    username = st.text_input("Nome de usuário", key="login_username")
    password = st.text_input("Senha", type="password", key="login_password")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("Entrar", use_container_width=True):
            if not username or not password:
                st.error("⚠️ Preencha todos os campos")
            else:
                user = authenticate_user(username, password)
                if user:
                    st.session_state.user_id = user.id
                    st.session_state.username = user.username
                    st.session_state.email = user.email
                    st.session_state.authenticated = True
                    st.success(f"✅ Bem-vindo, {user.username}!")
                    st.rerun()
                else:
                    st.error("❌ Nome de usuário ou senha incorretos")
    
    with col2:
        if st.button("Criar Conta", use_container_width=True):
            st.session_state.page = "register"
            st.rerun()


def register_page():
    """Renderiza a página de registro"""
    st.markdown("## 📝 Criar Conta")
    
    username = st.text_input("Nome de usuário", key="register_username", 
                             help="Mínimo 3 caracteres")
    email = st.text_input("Email", key="register_email")
    password = st.text_input("Senha", type="password", key="register_password",
                            help="Mínimo 6 caracteres")
    password_confirm = st.text_input("Confirmar Senha", type="password", 
                                     key="register_password_confirm")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("Registrar", use_container_width=True):
            # Validações
            if not all([username, email, password, password_confirm]):
                st.error("⚠️ Preencha todos os campos")
            elif len(username) < 3:
                st.error("⚠️ Nome de usuário deve ter no mínimo 3 caracteres")
            elif len(password) < 6:
                st.error("⚠️ Senha deve ter no mínimo 6 caracteres")
            elif password != password_confirm:
                st.error("⚠️ As senhas não coincidem")
            elif user_exists(username, email):
                st.error("⚠️ Usuário ou email já registrado")
            else:
                new_user = create_user(username, email, password)
                if new_user:
                    st.success("✅ Conta criada com sucesso! Faça login para continuar.")
                    st.session_state.page = "login"
                    st.rerun()
                else:
                    st.error("❌ Erro ao criar conta. Tente novamente.")
    
    with col2:
        if st.button("Voltar para Login", use_container_width=True):
            st.session_state.page = "login"
            st.rerun()


def auth_ui():
    """
    Gerencia a interface de autenticação.
    Renderiza login, registro ou retorna None quando autenticado.
    """
    
    # Inicializa a página se não existir
    if "page" not in st.session_state:
        st.session_state.page = "login"
    
    st.set_page_config(
        page_title="Gestão de Relatórios - Login",
        page_icon="📋",
        layout="centered"
    )
    
    # Header
    st.markdown("<h1 style='text-align: center;'>📋 Sistema de Relatórios</h1>", 
                unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; color: gray;'>Gestão de Atividades Técnicas</p>", 
                unsafe_allow_html=True)
    st.divider()
    
    # Renderiza a página apropriada
    if st.session_state.page == "login":
        login_page()
    elif st.session_state.page == "register":
        register_page()


def is_authenticated() -> bool:
    """Verifica se o usuário está autenticado"""
    return st.session_state.get("authenticated", False)


def get_current_user() -> dict or None:
    """Retorna os dados do usuário autenticado"""
    if is_authenticated():
        return {
            "id": st.session_state.get("user_id"),
            "username": st.session_state.get("username"),
            "email": st.session_state.get("email")
        }
    return None


def logout():
    """Faz o logout do usuário"""
    st.session_state.authenticated = False
    st.session_state.user_id = None
    st.session_state.username = None
    st.session_state.email = None
    st.rerun()
