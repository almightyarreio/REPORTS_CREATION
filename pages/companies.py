"""
Interface Streamlit para gestão de empresas
"""
import streamlit as st
from database import get_session
from database.models import Company, User
from reports.logic import rollover_open_tasks


def create_company_ui(user_id: int):
    """Interface para criar nova empresa"""
    st.markdown("### ➕ Criar Nova Empresa")
    
    company_name = st.text_input("Nome da Empresa", key="new_company_name")
    
    if st.button("Criar Empresa", use_container_width=True):
        if not company_name or len(company_name.strip()) == 0:
            st.error("⚠️ Nome da empresa não pode estar vazio")
        else:
            session = get_session()
            try:
                new_company = Company(
                    name=company_name.strip(),
                    owner_id=user_id
                )
                session.add(new_company)
                session.commit()
                st.success(f"✅ Empresa '{company_name}' criada com sucesso!")
                st.rerun()
            except Exception as e:
                st.error(f"❌ Erro ao criar empresa: {e}")
            finally:
                session.close()


def select_company_ui(user_id: int) -> int or None:
    """
    Interface para selecionar uma empresa.
    
    Returns:
        int: ID da empresa selecionada ou None
    """
    session = get_session()
    
    try:
        companies = session.query(Company).filter(
            Company.owner_id == user_id
        ).all()
        
        if not companies:
            st.warning("⚠️ Você não tem nenhuma empresa criada.")
            st.markdown("---")
            create_company_ui(user_id)
            return None
        
        st.markdown("### 🏢 Selecione uma Empresa")
        
        company_names = {c.id: c.name for c in companies}
        selected_id = st.selectbox(
            "Empresa",
            options=list(company_names.keys()),
            format_func=lambda x: company_names[x],
            key="company_selector"
        )
        
        return selected_id
    
    except Exception as e:
        st.error(f"❌ Erro ao buscar empresas: {e}")
        return None
    
    finally:
        session.close()


def list_companies_ui(user_id: int):
    """Exibe lista de empresas do usuário"""
    session = get_session()
    
    try:
        companies = session.query(Company).filter(
            Company.owner_id == user_id
        ).all()
        
        if not companies:
            st.info("Você não tem nenhuma empresa criada.")
        else:
            st.markdown("### 📊 Suas Empresas")
            
            for company in companies:
                col1, col2, col3 = st.columns([3, 1, 1])
                
                with col1:
                    st.markdown(f"**{company.name}**")
                
                with col2:
                    if st.button("Ver", key=f"view_{company.id}", use_container_width=True):
                        st.session_state.selected_company_id = company.id
                        st.rerun()
                
                with col3:
                    if st.button("❌", key=f"delete_{company.id}", use_container_width=True):
                        session.delete(company)
                        session.commit()
                        st.success("Empresa deletada!")
                        st.rerun()
    
    except Exception as e:
        st.error(f"❌ Erro: {e}")
    
    finally:
        session.close()
