# 🚀 GUIA PARA DESENVOLVIMENTO DO FRONTEND

**Documento preparado para as próximas alterações no Streamlit**

---

## 📌 ESTRUTURA RECOMENDADA

```
app.py (PRINCIPAL - router e gerenciador de páginas)
auth/
├── auth_ui.py ← USAR ESTE ARQUIVO
├── login.py
├── register.py
└── ...

pages/ (CRIE NOVAS PÁGINAS AQUI)
├── activities.py ← JÁ EXISTE (atividades)
├── companies.py ← JÁ EXISTE (empresas)
├── dashboard.py ← PRÓXIMO A CRIAR
├── export.py ← PRÓXIMO A CRIAR
└── settings.py ← PARA PERFIL DO USUÁRIO
```

---

## 🔑 CHAVE PARA SESSION STATE (Streamlit)

```python
# No início do seu app.py, adicione:
import streamlit as st

# Inicializar session_state
if 'user_id' not in st.session_state:
    st.session_state.user_id = None
if 'username' not in st.session_state:
    st.session_state.username = None
if 'company_id' not in st.session_state:
    st.session_state.company_id = None
if 'current_page' not in st.session_state:
    st.session_state.current_page = 'login'
```

---

## 🔐 FLUXO DE AUTENTICAÇÃO - PRONTO PARA USE

### Funções Disponíveis (já testadas):

```python
# Em auth/register.py
from auth.register import create_user, user_exists

# Em auth/login.py
from auth.login import authenticate_user, get_user_by_id

# Em auth/hashing.py
from auth.hashing import hash_password, verify_password
```

### Padrão de Implementação:

```python
# No auth_ui.py ou em uma página de login
if st.button("Login"):
    user = authenticate_user(username, password)
    if user:
        st.session_state.user_id = user.id
        st.session_state.username = user.username
        st.success("Login realizado com sucesso!")
        st.rerun()
    else:
        st.error("Usuário ou senha inválidos!")
```

---

## 🏢 GERENCIAMENTO DE EMPRESAS - PRONTO PARA USE

### Funções Disponíveis:

```python
from database.crud import (
    create_company,
    get_user_companies,
    get_company,
    update_company,
    delete_company
)
```

### Padrão de Implementação:

```python
# Listar empresas do usuário
companies = get_user_companies(user_id)

# Criar nova empresa
new_company = create_company(user_id, company_name)

# Selecionar empresa ativa
st.selectbox("Selecione a Empresa", [c.name for c in companies])
```

---

## 📋 CATEGORIAS E AÇÕES - PRONTO PARA USE

### Funções Disponíveis:

```python
from reports.categories import (
    create_category,
    create_action,
    get_categories,
    get_actions,
    delete_category,
    delete_action
)
```

### Padrão de Implementação:

```python
# Listar categorias
categories = get_categories(company_id)

# Criar categoria
category = create_category(company_id, name)

# Criar ação (subcategoria)
action = create_action(category_id, name)
```

---

## 📝 REGISTRO DE ATIVIDADES - PRONTO PARA USE

### Funções Disponíveis:

```python
from reports.logic import (
    create_task,        # Criar tarefa com validação de horários
    get_tasks_of_day,   # Buscar tarefas do dia
    close_task,         # Fechar tarefa
    total_hours_of_day, # Calcular total de horas
    get_open_tasks,     # Tarefas abertas (para encadeamento)
    rollover_tasks      # Migrar tarefas abertas para próximo dia
)
```

### Padrão de Implementação:

```python
# Criar tarefa com validação automática de encadeamento
task = create_task(
    user_id=user_id,
    company_id=company_id,
    action_id=action_id,
    task_date=date.today(),
    start_time=start_time,
    end_time=end_time,
    description=description
)

# Listar tarefas do dia
tasks = get_tasks_of_day(user_id, company_id, date.today())

# Total de horas do dia
total = total_hours_of_day(user_id, company_id, date.today())
```

---

## 📊 EXPORTAÇÃO - PRONTO PARA USE

### Funções Disponíveis:

```python
from reports.export import (
    export_tasks_to_csv,
    export_tasks_to_excel,
    export_tasks_to_pdf
)
```

### Padrão de Implementação:

```python
# Exportar para CSV
csv_content = export_tasks_to_csv(
    company_id=company_id,
    user_id=user_id,
    date_start=date_start,
    date_end=date_end
)

# Oferecer download no Streamlit
st.download_button(
    label="Baixar CSV",
    data=csv_content,
    file_name="relatorio.csv",
    mime="text/csv"
)
```

---

## 🛠️ COMPONENTES STREAMLIT ÚTEIS

### Para Upload/Download:

```python
# Download de arquivo
st.download_button(
    label="Baixar Relatório",
    data=file_data,
    file_name="relatorio.xlsx",
    mime="application/vnd.ms-excel"
)

# Upload de arquivo
uploaded_file = st.file_uploader("Escolha um arquivo")
```

### Para Formulários:

```python
# Colunas para layout
col1, col2 = st.columns(2)
with col1:
    name = st.text_input("Nome")
with col2:
    email = st.text_input("Email")

# Seletor
selected = st.selectbox("Opções", options)

# Data e hora
date = st.date_input("Data")
time = st.time_input("Hora")

# Texto multilinha
description = st.text_area("Descrição")
```

### Para Exibição:

```python
# Tabela
st.dataframe(df)

# Métrica
st.metric("Total de Horas", "8:30")

# Container expandível
with st.expander("Mais detalhes"):
    st.write("Conteúdo detalhado")

# Aviso/Erro/Sucesso
st.warning("Atenção")
st.error("Erro")
st.success("Sucesso!")
st.info("Informação")
```

---

## 📁 IMPORTE NECESSÁRIOS NO APP.PY

```python
import streamlit as st
from datetime import datetime, date
from database import init_db, get_session
from database.models import User, Company, Category, Action, Task

# Auth
from auth.login import authenticate_user, get_user_by_id
from auth.register import create_user, user_exists

# CRUD
from database.crud import (
    create_company, get_user_companies, get_company,
    update_company, delete_company
)

# Reports
from reports.categories import (
    create_category, create_action, get_categories, get_actions,
    delete_category, delete_action
)
from reports.logic import (
    create_task, get_tasks_of_day, close_task,
    total_hours_of_day, get_open_tasks, rollover_tasks
)
from reports.export import (
    export_tasks_to_csv, export_tasks_to_excel, export_tasks_to_pdf
)

# Utils
from utils.time_utils import format_time, get_duration
```

---

## 🔄 PADRÃO RECOMENDADO - ROTEADOR DE PÁGINAS

```python
def main():
    st.set_page_config(page_title="Sistema de Relatórios", layout="wide")
    
    # Inicializar DB
    init_db()
    
    # Inicializar session_state
    if 'page' not in st.session_state:
        st.session_state.page = 'login'
    
    # Router
    if st.session_state.user_id is None:
        # Página de Login/Registro
        show_auth_page()
    else:
        # Menu principal
        with st.sidebar:
            st.write(f"👤 {st.session_state.username}")
            page = st.radio("Menu", [
                "Dashboard",
                "Atividades",
                "Empresas",
                "Categorias",
                "Exportar",
                "Sair"
            ])
        
        # Renderizar página selecionada
        if page == "Dashboard":
            show_dashboard()
        elif page == "Atividades":
            show_activities()
        elif page == "Empresas":
            show_companies()
        # ... outras páginas
        elif page == "Sair":
            st.session_state.user_id = None
            st.rerun()

if __name__ == "__main__":
    main()
```

---

## ✅ PRÉ-REQUISITOS ANTES DE COMEÇAR

- [ ] Backend está 100% funcional (testes passando)
- [ ] Banco de dados está operacional
- [ ] Todas as funções CRUD foram testadas
- [ ] Exports funcionam (CSV, Excel, PDF)
- [ ] Você entende o fluxo de autenticação
- [ ] Você entende a estrutura de session_state do Streamlit

---

## 💡 DICAS IMPORTANTES

1. **Use `st.rerun()`** para atualizar a página após alterações
2. **Sempre valide no backend**, nunca apenas no frontend
3. **Use `st.session_state`** para persistência entre reruns
4. **Cache com `@st.cache_data`** para queries pesadas
5. **Trate erros com try/except** e mostre mensagens user-friendly
6. **Use `st.spinner()`** para operações demoradas
7. **Organize em funções** para cada seção da UI
8. **Use columns/containers** para layout responsivo

---

## 📞 PRÓXIMAS ETAPAS

1. Implementar página de login (auth_ui.py)
2. Implementar página de registro
3. Criar dashboard com métricas principais
4. Implementar sidebar com navegação
5. Criar interface de atividades
6. Criar interface de exportação
7. Testes de integração frontend-backend

---

**TUDO PRONTO PARA COMEÇAR O FRONTEND! 🎉**
