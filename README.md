# 📋 Sistema de Gestão de Relatórios Técnicos Diários

Aplicação web desenvolvida com **Python** e **Streamlit** para gestão de relatórios técnicos diários, com suporte a múltiplas empresas (multi-tenant).

## 🎯 Funcionalidades

### ✅ Implementado
- ✅ **Sistema de Autenticação**: Login e registro de usuários
- ✅ **Persistência de Sessão**: Usuário permanece logado durante a navegação
- ✅ **Banco de Dados**: SQLAlchemy com SQLite
- ✅ **Gestão de Empresas**: Criar e selecionar empresas (multi-tenant)
- ✅ **Categorias e Ações**: Criar e gerenciar categorias de atividades e ações vinculadas
- ✅ **Registro de Atividades**: Lançamento de atividades com cálculo automático de tempo  
- ✅ **Encadeamento de Horários**: Cada atividade começa onde a anterior terminou (chaining)
- ✅ **Gestão de Status**: Atividades abertas e fechadas
- ✅ **Rollover Automático**: Atividades abertas migram para o dia seguinte
- ✅ **Exportação de Relatórios**: PDF, Excel e CSV

### 🚧 Em Desenvolvimento
- 🚧 Dashboard com gráficos e estatísticas
- 🚧 Sistema de permissões (Admin, Técnico)
- 🚧 Sincronização com API externa

## 📁 Estrutura do Projeto

```
Reports_Creation/
├── app.py                    # Ponto de entrada principal
├── auth/                     # Módulo de autenticação
│   ├── __init__.py
│   ├── auth_ui.py           # Interface Streamlit de login/registro
│   ├── hashing.py           # Hash de senhas (bcrypt)
│   ├── login.py             # Lógica de autenticação
│   └── register.py          # Lógica de criação de usuário
├── database/                 # Módulo de banco de dados
│   ├── __init__.py          # Configuração de SQLAlchemy
│   ├── models.py            # Modelos (User, Company, Task, etc)
│   └── crud.py              # Operações CRUD
├── reports/                  # Módulo de relatórios
│   ├── __init__.py
│   ├── categories.py        # Gerenciar categorias e ações
│   ├── logic.py             # Cálculo de horas e encadeamento
│   └── export.py            # Exportação (PDF, Excel, CSV)
├── utils/                    # Funções auxiliares
│   ├── __init__.py
│   └── time_utils.py        # Formatação de tempo
├── pages/                    # Páginas da aplicação
│   ├── __init__.py
│   ├── companies.py         # Gestão de empresas
│   └── activities.py        # Registro e visualização de atividades
├── test_auth.py             # Testes de autenticação
├── test_reports.py          # Testes de relatórios
├── requirements.txt         # Dependências do projeto
└── README.md                # Este arquivo
```

## 🚀 Como Usar

### 1. Instalação de Dependências

```bash
pip install -r requirements.txt
```

### 2. Executar a Aplicação

```bash
streamlit run app.py
```

A aplicação abrirá em `http://localhost:8501`

### 3. Primeiro Acesso

1. Clique em **"Criar Conta"**
2. Preencha os dados:
   - **Nome de usuário**: Mínimo 3 caracteres
   - **Email**: Email válido
   - **Senha**: Mínimo 6 caracteres
3. Confirme a senha
4. Clique em **"Registrar"**
5. Faça login com suas credenciais

### 4. Criar uma Empresa

1. Após fazer login, clique em **"+ Criar Nova Empresa"** na barra lateral
2. Digite o nome da empresa e clique em **"Criar Empresa"**
3. Selecione a empresa na barra lateral

### 5. Gerenciar Categorias e Ações

1. Vá para a aba **"Categorias"**
2. Clique em **"Criar"**
3. Crie categorias (ex: "Manutenção Preventiva")
4. Crie ações para cada categoria (ex: "Limpeza de rack")

### 6. Registrar Atividades

1. Vá para a aba **"Atividades"** → **"Registrar"**
2. Selecione a categoria e a ação
3. Defina a duração em minutos (o horário é calculado automaticamente)
4. Clique em **"Registrar Atividade"**

**Nota**: Cada atividade começa automaticamente onde a anterior terminou!

### 7. Visualizar Atividades

1. Vá para a aba **"Atividades"** → **"Visualizar"**
2. Veja todas as atividades do dia separadas por status
3. Feche atividades clicando em **"Fechar"**
4. Reabra atividades fechadas clicando em **"Reabrir"**

### 8. Exportar Relatórios

1. Vá para a aba **"Atividades"** → **"Exportar"**
2. Download em:
   - 📥 **CSV** - Para planilhas genéricas
   - 📥 **Excel** - Com formatação profissional
   - 📥 **PDF** - Para envios e impressões

## 🔐 Segurança

- Senhas são hashificadas usando **bcrypt** (rounds=12)
- Sessão persistente no `st.session_state`
- Validações de entrada em todo o sistema
- Banco de dados isolado por empresa (multi-tenant)

## 🗄️ Banco de Dados

O banco de dados SQLite é criado automaticamente em:
```
data/app.db
```

### Tabelas
- **users**: Usuários do sistema
- **companies**: Empresas (multi-tenant)
- **categories**: Categorias de atividades
- **actions**: Ações dentro de categorias
- **tasks**: Atividades/tarefas diárias

## 🧪 Testes

Executar testes de autenticação:
```bash
python test_auth.py
```

Executar testes de relatórios:
```bash
python test_reports.py
```

## 📋 Lógica de Negócio

### Encadeamento de Atividades (Chaining)
Quando uma atividade é registrada, o sistema:
1. Busca a última atividade do dia
2. Define o horário de início como o fim da anterior
3. Calcula automaticamente o horário de fim

### Status das Atividades
- **Aberta (open)**: Atividade em andamento, pode ser fechada
- **Fechada (closed)**: Atividade concluída, contabilizada no relatório
- **Pendente (pending)**: Atividades abertas do dia anterior

### Rollover de Atividades
Quando o usuário faz login em um novo dia:
- Atividades abertas (aberta/pendente) são automaticamente movidas para hoje
- Continuam abertas até o fechamento

## 📝 Exemplos de Uso

### Exemplo 1: Registrar um dia de trabalho

```
08:00 - Limpeza de rack (1h)
09:00 - Troca de conectores (1.5h)
10:30 - Atendimento ao cliente (1h)
11:30 - Pausa para almoço
```

Total: 3.5 horas (apenas atividades fechadas)

### Exemplo 2: Atividade aberta no fim do dia

Se você registrou:
- 08:00 - Manutenção Servidor (2h) ✅ Fechada
- 10:00 - Suporte Técnico (1h) 🔴 Aberta

O total do dia será 2h, mas a atividade de 1h aberta:
- Será sinalizada visualmente
- Migra para amanhã se não for fechada
- Permanece listada como aberta

## 🛠️ Modificações Futuras

- [ ] Dashboard com gráficos e estatísticas
- [ ] Sistema de permissões e papéis
- [ ] Filtros de data avançados
- [ ] Integração com APIs de terceiros
- [ ] Notificações de atividades abertas
- [ ] Relatórios personalizados
- [ ] Sincronização em nuvem
- [ ] Modo dark/light

## 📞 Suporte

Para dúvidas ou bugs, entre em contato com o time de desenvolvimento.

---

## 📝 Técnicas Utilizadas

- **Streamlit**: Framework web para Python
- **SQLAlchemy**: ORM para gerenciamento de banco de dados
- **SQLite**: Banco de dados leve e embarcado
- **bcrypt**: Hashing seguro de senhas
- **openpyxl**: Geração de arquivos Excel
- **reportlab**: Geração de PDFs
- **python-dateutil**: Manipulação de datas

---

**Data**: 10 de fevereiro de 2026

