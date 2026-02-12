"""
Script de teste para validar o módulo de relatórios
Execute com: python test_reports.py
"""
import sys
from datetime import datetime, timedelta
from database import init_db
from auth.register import create_user
from reports.categories import create_category, create_action, get_categories, get_actions
from reports.logic import (
    create_task, get_tasks_of_day, close_task, 
    total_hours_of_day, get_open_tasks
)


def test_reports():
    """Testa o módulo de relatórios"""
    print("=" * 60)
    print("🧪 TESTES DO MÓDULO DE RELATÓRIOS")
    print("=" * 60)
    
    # Inicializa o banco
    print("\n1️⃣  Inicializando banco de dados...")
    try:
        init_db()
        print("✅ Banco de dados inicializado!")
    except Exception as e:
        print(f"❌ Erro: {e}")
        return False
    
    # Cria usuário de teste
    print("\n2️⃣  Criando usuário de teste...")
    user = create_user("techuser", "tech@example.com", "password123")
    if not user:
        print("❌ Erro ao criar usuário")
        return False
    print(f"✅ Usuário criado: {user.username}")
    
    user_id = user.id
    company_id = 1  # Será criada quando criarmos a primeira empresa
    
    # Cria uma empresa (mock)
    from database import get_session
    from database.models import Company
    session = get_session()
    try:
        company = Company(name="Tech Solutions", owner_id=user_id)
        session.add(company)
        session.commit()
        session.refresh(company)
        company_id = company.id
        print(f"✅ Empresa criada: {company.name}")
    finally:
        session.close()
    
    # Testa criação de categorias
    print("\n3️⃣  Testando criação de categorias...")
    category1 = create_category(company_id, "Manutenção Preventiva")
    category2 = create_category(company_id, "Suporte Técnico")
    
    if category1 and category2:
        print(f"✅ Categorias criadas:")
        print(f"   • {category1.name}")
        print(f"   • {category2.name}")
    else:
        print("❌ Erro ao criar categorias")
        return False
    
    # Testa criação de ações
    print("\n4️⃣  Testando criação de ações...")
    action1 = create_action(category1.id, "Limpeza de rack")
    action2 = create_action(category1.id, "Troca de conectores")
    action3 = create_action(category2.id, "Atendimento ao cliente")
    
    if action1 and action2 and action3:
        print(f"✅ Ações criadas:")
        print(f"   • {action1.name} ({category1.name})")
        print(f"   • {action2.name} ({category1.name})")
        print(f"   • {action3.name} ({category2.name})")
    else:
        print("❌ Erro ao criar ações")
        return False
    
    # Testa criação de tarefas
    print("\n5️⃣  Testando criação de tarefas...")
    start_time = datetime.now().replace(hour=8, minute=0, second=0, microsecond=0)
    
    task1 = create_task(user_id, company_id, action1.id, 60, start_time)  # 1 hora
    task2 = create_task(user_id, company_id, action2.id, 90)  # 1.5 horas (após task1)
    task3 = create_task(user_id, company_id, action3.id, 45)  # 45 min (após task2)
    
    if task1 and task2 and task3:
        print("✅ Tarefas criadas:")
        print(f"   • {task1.action.name}: {task1.start_time.strftime('%H:%M')} - {task1.end_time.strftime('%H:%M')} ({task1.duration_hours}h)")
        print(f"   • {task2.action.name}: {task2.start_time.strftime('%H:%M')} - {task2.end_time.strftime('%H:%M')} ({task2.duration_hours}h)")
        print(f"   • {task3.action.name}: {task3.start_time.strftime('%H:%M')} - {task3.end_time.strftime('%H:%M')} ({task3.duration_hours}h)")
    else:
        print("❌ Erro ao criar tarefas")
        return False
    
    # Testa fechamento de tarefas
    print("\n6️⃣  Testando fechamento de tarefas...")
    if close_task(task1.id) and close_task(task2.id):
        print("✅ Tarefas fechadas com sucesso")
    else:
        print("❌ Erro ao fechar tarefas")
        return False
    
    # Testa total de horas
    print("\n7️⃣  Testando cálculo total de horas...")
    total = total_hours_of_day(user_id, company_id)
    expected = 2.5  # 1h + 1.5h (apenas fechadas)
    
    if total == expected:
        print(f"✅ Total de horas: {total}h (apenas tarefas fechadas)")
    else:
        print(f"❌ Total incorreto. Esperado: {expected}h, Obtido: {total}h")
        return False
    
    # Testa tarefas abertas
    print("\n8️⃣  Testando listagem de tarefas abertas...")
    open_tasks = get_open_tasks(user_id, company_id)
    
    if len(open_tasks) == 1 and open_tasks[0].id == task3.id:
        print(f"✅ {len(open_tasks)} tarefa aberta encontrada: {open_tasks[0].action.name}")
    else:
        print(f"❌ Erro ao listar tarefas abertas, encontradas: {len(open_tasks)}")
        return False
    
    # Testa listagem de tarefas do dia
    print("\n9️⃣  Testando listagem de tarefas do dia...")
    tasks_of_day = get_tasks_of_day(user_id, company_id)
    
    if len(tasks_of_day) == 3:
        print(f"✅ {len(tasks_of_day)} tarefas encontradas para hoje")
    else:
        print(f"❌ Esperado 3 tarefas, encontradas {len(tasks_of_day)}")
        return False
    
    print("\n" + "=" * 60)
    print("✅ TODOS OS TESTES PASSARAM!")
    print("=" * 60)
    return True


if __name__ == "__main__":
    success = test_reports()
    sys.exit(0 if success else 1)
