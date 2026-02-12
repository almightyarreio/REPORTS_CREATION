"""
APLICAÇÃO PRINCIPAL - Sistema de Gestão de Relatórios Técnicos Diários
Desenvolvido com Streamlit e SQLAlchemy
"""
import streamlit as st
from datetime import datetime
from database import init_db
from auth.auth_ui import auth_ui, is_authenticated, get_current_user, logout
from pages.companies import select_company_ui, list_companies_ui
from pages.activities import (
    manage_categories_ui, register_activity_ui, 
    list_activities_ui, export_report_ui
)
from reports.logic import rollover_open_tasks

# Configuração da página
st.set_page_config(
    page_title="Gestão de Relatórios",
    page_icon="📋",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Inicializa o banco de dados
init_db()

# Inicializa session_state
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if "selected_company_id" not in st.session_state:
    st.session_state.selected_company_id = None

if "last_login_date" not in st.session_state:
    st.session_state.last_login_date = None

# Se não autenticado, exibe a UI de autenticação
if not is_authenticated():
    auth_ui()
else:
    # Usuário autenticado - Exibe a aplicação principal
    current_user = get_current_user()
    user_id = current_user['id']
    
    # Verificar rollover de atividades abertas
    today = datetime.now().date().isoformat()
    if st.session_state.last_login_date != today and st.session_state.selected_company_id:
        rollover_open_tasks(user_id, st.session_state.selected_company_id)
        st.session_state.last_login_date = today
    
    # Sidebar com menu de navegação
    with st.sidebar:
        st.markdown("### 📋 Menu Principal")
        st.markdown(f"**Usuário:** {current_user['username']}")
        st.markdown(f"**Email:** {current_user['email']}")
        st.divider()
        
        # Seleção de empresa
        company_id = select_company_ui(user_id)
        
        if company_id:
            st.session_state.selected_company_id = company_id
            st.divider()
            
            page = st.radio(
                "Navegação",
                ["Atividades", "Categorias", "Relatórios", "Empresas"]
            )
        else:
            page = "Empresas"
        
        st.divider()
        
        if st.button("🚪 Sair", use_container_width=True):
            logout()
    
    # Renderização das páginas
    if page == "Atividades" and st.session_state.selected_company_id:
        st.markdown("# ➕ Registro de Atividades")
        
        tab1, tab2, tab3 = st.tabs(["Registrar", "Visualizar", "Exportar"])
        
        with tab1:
            register_activity_ui(user_id, st.session_state.selected_company_id)
        
        with tab2:
            list_activities_ui(user_id, st.session_state.selected_company_id)
        
        with tab3:
            export_report_ui(user_id, st.session_state.selected_company_id)
    
    elif page == "Categorias" and st.session_state.selected_company_id:
        st.markdown("# 📂 Gerenciar Categorias e Ações")
        manage_categories_ui(st.session_state.selected_company_id)
    
    elif page == "Relatórios" and st.session_state.selected_company_id:
        st.markdown("# 📊 Relatórios")
        st.info("🚧 Relatórios avançados em desenvolvimento...")
    
    elif page == "Empresas":
        st.markdown("# 🏢 Gestão de Empresas")
        list_companies_ui(user_id)
    
    else:
        st.warning("⚠️ Selecione uma empresa na barra lateral para continuar.")
