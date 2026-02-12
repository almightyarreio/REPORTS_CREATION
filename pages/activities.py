"""
Interface Streamlit para registro de atividades
"""
import streamlit as st
from datetime import datetime, timedelta
from database import get_session
from reports.categories import get_categories, get_actions, create_category, create_action
from reports.logic import (
    create_task, get_tasks_of_day, get_open_tasks, 
    close_task, reopen_task, delete_task, total_hours_of_day
)
from reports.export import generate_summary, export_tasks_to_csv, export_tasks_to_excel, export_tasks_to_pdf
from utils.time_utils import format_datetime, format_time, hours_to_string


def manage_categories_ui(company_id: int):
    """Interface para gerenciar categorias e ações"""
    st.markdown("### 📂 Categorias e Ações")
    
    # Abas para visualizar e criar
    tab1, tab2 = st.tabs(["Visualizar", "Criar"])
    
    with tab1:
        categories = get_categories(company_id)
        
        if not categories:
            st.info("Nenhuma categoria criada ainda.")
        else:
            for category in categories:
                with st.expander(f"📁 {category.name}"):
                    actions = get_actions(category.id)
                    
                    if not actions:
                        st.markdown("_Nenhuma ação criada_")
                    else:
                        for action in actions:
                            st.markdown(f"• {action.name}")
    
    with tab2:
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Nova Categoria**")
            new_category_name = st.text_input(
                "Nome da categoria",
                key="new_category_name"
            )
            
            if st.button("Criar Categoria", use_container_width=True):
                if new_category_name:
                    from reports.categories import create_category
                    result = create_category(company_id, new_category_name)
                    if result:
                        st.success(f"✅ Categoria '{new_category_name}' criada!")
                        st.rerun()
                    else:
                        st.error("❌ Erro ao criar categoria")
                else:
                    st.error("⚠️ Digite um nome para a categoria")
        
        with col2:
            st.markdown("**Nova Ação**")
            
            categories = get_categories(company_id)
            if not categories:
                st.info("Crie uma categoria primeiro!")
            else:
                category_names = {c.id: c.name for c in categories}
                selected_category = st.selectbox(
                    "Selecione a categoria",
                    options=list(category_names.keys()),
                    format_func=lambda x: category_names[x],
                    key="select_category_for_action"
                )
                
                new_action_name = st.text_input(
                    "Nome da ação",
                    key="new_action_name"
                )
                
                if st.button("Criar Ação", use_container_width=True):
                    if new_action_name:
                        result = create_action(selected_category, new_action_name)
                        if result:
                            st.success(f"✅ Ação '{new_action_name}' criada!")
                            st.rerun()
                        else:
                            st.error("❌ Erro ao criar ação")
                    else:
                        st.error("⚠️ Digite um nome para a ação")


def register_activity_ui(user_id: int, company_id: int):
    """Interface para registrar novas atividades"""
    st.markdown("### ➕ Registrar Atividade")
    
    categories = get_categories(company_id)
    
    if not categories:
        st.warning("⚠️ Nenhuma categoria disponível. Crie uma em Gerenciar Categorias.")
        return
    
    col1, col2 = st.columns(2)
    
    with col1:
        category_names = {c.id: c.name for c in categories}
        selected_category_id = st.selectbox(
            "Categoria",
            options=list(category_names.keys()),
            format_func=lambda x: category_names[x],
            key="activity_category"
        )
    
    with col2:
        actions = get_actions(selected_category_id)
        if not actions:
            st.warning("⚠️ Nenhuma ação criada para esta categoria.")
            return
        
        action_names = {a.id: a.name for a in actions}
        selected_action_id = st.selectbox(
            "Ação",
            options=list(action_names.keys()),
            format_func=lambda x: action_names[x],
            key="activity_action"
        )
    
    col1, col2 = st.columns(2)
    
    with col1:
        duration_minutes = st.number_input(
            "Duração (minutos)",
            min_value=1,
            max_value=480,
            value=30,
            step=5,
            key="activity_duration"
        )
    
    with col2:
        start_time = st.time_input(
            "Horário de Início (opcional)",
            value=datetime.now().time(),
            key="activity_start_time"
        )
    
    if st.button("Registrar Atividade", use_container_width=True, type="primary"):
        # Converte time para datetime
        start_datetime = datetime.combine(datetime.now().date(), start_time)
        
        task = create_task(
            user_id=user_id,
            company_id=company_id,
            action_id=selected_action_id,
            duration_minutes=duration_minutes,
            start_time=start_datetime
        )
        
        if task:
            st.success(
                f"✅ Atividade registrada! "
                f"{hours_to_string(task.duration_hours)} "
                f"({task.start_time.strftime('%H:%M')} - {task.end_time.strftime('%H:%M')})"
            )
            st.rerun()
        else:
            st.error("❌ Erro ao registrar atividade")


def list_activities_ui(user_id: int, company_id: int):
    """Interface para listar e gerenciar atividades"""
    st.markdown("### 📋 Atividades do Dia")
    
    summary = generate_summary(user_id, company_id)
    
    # Métricas
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total de Horas", summary["total_hours_formatted"], summary["total_hours"])
    with col2:
        st.metric("Atividades Fechadas", summary["closed_tasks"])
    with col3:
        st.metric("Atividades Abertas", summary["open_tasks"])
    
    st.divider()
    
    tasks = summary["tasks"]
    
    if not tasks:
        st.info("ℹ️ Nenhuma atividade registrada hoje.")
    else:
        # Separar por status
        tab1, tab2 = st.tabs(["Fechadas", "Abertas"])
        
        with tab1:
            closed_tasks = [t for t in tasks if t.status == "closed"]
            if not closed_tasks:
                st.info("Nenhuma atividade fechada")
            else:
                for task in closed_tasks:
                    with st.container(border=True):
                        col1, col2, col3 = st.columns([2, 1, 1])
                        
                        with col1:
                            category = task.action.category.name if task.action else "N/A"
                            action = task.action.name if task.action else "N/A"
                            st.markdown(
                                f"**{category}** → {action}\n"
                                f"⏰ {task.start_time.strftime('%H:%M')} - {task.end_time.strftime('%H:%M')} "
                                f"({hours_to_string(task.duration_hours)})"
                            )
                        
                        with col2:
                            if st.button("Reabrir", key=f"reopen_{task.id}", use_container_width=True):
                                if reopen_task(task.id):
                                    st.success("✅ Atividade reaberta!")
                                    st.rerun()
                        
                        with col3:
                            if st.button("❌", key=f"delete_closed_{task.id}", use_container_width=True):
                                if delete_task(task.id):
                                    st.success("✅ Deletado!")
                                    st.rerun()
        
        with tab2:
            open_tasks = [t for t in tasks if t.status in ["open", "pending"]]
            if not open_tasks:
                st.info("Nenhuma atividade aberta")
            else:
                for task in open_tasks:
                    with st.container(border=True):
                        col1, col2, col3 = st.columns([2, 1, 1])
                        
                        with col1:
                            category = task.action.category.name if task.action else "N/A"
                            action = task.action.name if task.action else "N/A"
                            st.markdown(
                                f"**{category}** → {action}\n"
                                f"⏰ {task.start_time.strftime('%H:%M')} - {task.end_time.strftime('%H:%M')} "
                                f"({hours_to_string(task.duration_hours)})\n"
                                f"**Status:** 🔴 Aberta"
                            )
                        
                        with col2:
                            if st.button("Fechar", key=f"close_{task.id}", use_container_width=True):
                                if close_task(task.id):
                                    st.success("✅ Atividade fechada!")
                                    st.rerun()
                        
                        with col3:
                            if st.button("❌", key=f"delete_open_{task.id}", use_container_width=True):
                                if delete_task(task.id):
                                    st.success("✅ Deletado!")
                                    st.rerun()


def export_report_ui(user_id: int, company_id: int):
    """Interface para exportar relatórios"""
    st.markdown("### 📊 Exportar Relatório")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        csv_content = export_tasks_to_csv(user_id, company_id)
        st.download_button(
            label="📥 CSV",
            data=csv_content,
            file_name=f"relatorio_{datetime.now().strftime('%d_%m_%Y')}.csv",
            mime="text/csv",
            use_container_width=True
        )
    
    with col2:
        excel_content = export_tasks_to_excel(user_id, company_id)
        if excel_content:
            st.download_button(
                label="📥 Excel",
                data=excel_content,
                file_name=f"relatorio_{datetime.now().strftime('%d_%m_%Y')}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True
            )
    
    with col3:
        pdf_content = export_tasks_to_pdf(user_id, company_id)
        if pdf_content:
            st.download_button(
                label="📥 PDF",
                data=pdf_content,
                file_name=f"relatorio_{datetime.now().strftime('%d_%m_%Y')}.pdf",
                mime="application/pdf",
                use_container_width=True
            )
    
    st.divider()
    st.info("✅ Relatórios prontos para download!")
