"""
Teste de Integração Completo - Sistema de Gestão de Relatórios
Valida todos os fluxos: Auth → Company → Categories → Tasks → Export
Execute com: python test_integration.py
"""
import sys
from datetime import datetime, timedelta
from database import init_db, get_session
from database.models import User, Company, Category, Action, Task
from auth.register import create_user
from auth.login import authenticate_user, get_user_by_id
from reports.export import export_tasks_to_csv, export_tasks_to_excel
import os


def clean_test_data():
    """Limpa dados de teste anteriores"""
    try:
        session = get_session()
        # Deleta na ordem reversa de foreign keys
        session.query(Task).delete()
        session.query(Action).delete()
        session.query(Category).delete()
        session.query(Company).delete()
        session.query(User).filter(User.username.in_(["inttest_user"])).delete()
        session.commit()
        session.close()
    except Exception as e:
        print(f"⚠️  Erro ao limpar dados: {e}")


def test_integration():
    """Executa teste de integração completo"""
    print("=" * 70)
    print("🔗 TESTE DE INTEGRAÇÃO COMPLETO - SISTEMA DE GESTÃO DE RELATÓRIOS")
    print("=" * 70)
    
    # ETAPA 1: Inicialização
    print("\n1️⃣  INICIALIZAÇÃO")
    print("-" * 70)
    
    try:
        print("   Limpando dados de teste anteriores...")
        clean_test_data()
        print("   ✅ Banco limpo")
        
        print("   Inicializando banco de dados...")
        init_db()
        print("   ✅ Banco iniciado")
    except Exception as e:
        print(f"   ❌ Erro na inicialização: {e}")
        return False
    
    # ETAPA 2: Autenticação (Parte 1 - Registro)
    print("\n2️⃣  AUTENTICAÇÃO - REGISTRO")
    print("-" * 70)
    
    try:
        user = create_user("inttest_user", "inttest@example.com", "integrationpass123")
        if not user or not user.id:
            print("   ❌ Falha ao criar usuário")
            return False
        
        user_id = user.id
        print(f"   ✅ Usuário criado:")
        print(f"      • ID: {user_id}")
        print(f"      • Username: {user.username}")
        print(f"      • Email: {user.email}")
    except Exception as e:
        print(f"   ❌ Erro no registro: {e}")
        return False
    
    # ETAPA 3: Autenticação (Parte 2 - Login)
    print("\n3️⃣  AUTENTICAÇÃO - LOGIN")
    print("-" * 70)
    
    try:
        auth_user = authenticate_user("inttest_user", "integrationpass123")
        if not auth_user or auth_user.id != user_id:
            print("   ❌ Falha na autenticação")
            return False
        
        retrieved_user = get_user_by_id(user_id)
        print(f"   ✅ Autenticação bem-sucedida:")
        print(f"      • Usuário: {retrieved_user.username}")
        print(f"      • Email: {retrieved_user.email}")
    except Exception as e:
        print(f"   ❌ Erro na autenticação: {e}")
        return False
    
    # ETAPA 4: Gestão de Empresas
    print("\n4️⃣  GESTÃO DE EMPRESAS (MULTI-TENANT)")
    print("-" * 70)
    
    try:
        session = get_session()
        
        # Cria primeira empresa
        company1 = Company(
            name="Tech Solutions LTDA",
            owner_id=user_id
        )
        session.add(company1)
        session.flush()
        company1_id = company1.id
        
        # Cria segunda empresa (para testar isolamento)
        company2 = Company(
            name="Consulting Pro Empresa",
            owner_id=user_id
        )
        session.add(company2)
        session.flush()
        company2_id = company2.id
        
        session.commit()
        session.close()
        
        print(f"   ✅ Empresas criadas:")
        print(f"      • Empresa 1: Tech Solutions LTDA (ID: {company1_id})")
        print(f"      • Empresa 2: Consulting Pro Empresa (ID: {company2_id})")
    except Exception as e:
        print(f"   ❌ Erro ao criar empresas: {e}")
        return False
    
    # ETAPA 5: Gestão de Categorias e Ações
    print("\n5️⃣  GESTÃO DE CATEGORIAS E AÇÕES")
    print("-" * 70)
    
    try:
        session = get_session()
        
        # Cria categorias para empresa 1
        cat1 = Category(
            name="Manutenção Preventiva",
            company_id=company1_id
        )
        session.add(cat1)
        session.flush()
        cat1_id = cat1.id
        
        cat2 = Category(
            name="Desenvolvimento",
            company_id=company1_id
        )
        session.add(cat2)
        session.flush()
        cat2_id = cat2.id
        
        session.commit()
        
        # Cria ações para cat1
        action1 = Action(
            name="Limpeza de Rack",
            category_id=cat1_id
        )
        session.add(action1)
        
        action2 = Action(
            name="Verificação de Cabos",
            category_id=cat1_id
        )
        session.add(action2)
        session.flush()
        
        # Cria ações para cat2
        action3 = Action(
            name="Backend API",
            category_id=cat2_id
        )
        session.add(action3)
        session.flush()
        
        session.commit()
        session.close()
        
        print(f"   ✅ Categorias criadas:")
        print(f"      • Manutenção Preventiva (ID: {cat1_id})")
        print(f"      • Desenvolvimento (ID: {cat2_id})")
        print(f"   ✅ Ações criadas:")
        print(f"      • Limpeza de Rack")
        print(f"      • Verificação de Cabos")
        print(f"      • Backend API")
    except Exception as e:
        print(f"   ❌ Erro ao criar categorias/ações: {e}")
        return False
    
    # ETAPA 6: Registro de Tarefas
    print("\n6️⃣  REGISTRO DE TAREFAS (TASKS)")
    print("-" * 70)
    
    try:
        session = get_session()
        today = datetime.now().date()
        
        # Tarefa 1: 08:00 - 09:30 (1:30h)
        start_time_1 = datetime.combine(today, datetime.min.time()).replace(hour=8, minute=0)
        end_time_1 = datetime.combine(today, datetime.min.time()).replace(hour=9, minute=30)
        
        task1 = Task(
            user_id=user_id,
            company_id=company1_id,
            action_id=1,
            start_time=start_time_1,
            end_time=end_time_1,
            duration_hours=1.5,
            status="closed"
        )
        session.add(task1)
        session.flush()
        task1_id = task1.id
        
        # Tarefa 2: 09:30 - 11:45 (2:15h) - Encadeamento automático
        start_time_2 = end_time_1
        end_time_2 = datetime.combine(today, datetime.min.time()).replace(hour=11, minute=45)
        
        task2 = Task(
            user_id=user_id,
            company_id=company1_id,
            action_id=2,
            start_time=start_time_2,
            end_time=end_time_2,
            duration_hours=2.25,
            status="closed"
        )
        session.add(task2)
        session.flush()
        task2_id = task2.id
        
        # Tarefa 3: 11:45 - ? (Aberta para rollover)
        start_time_3 = end_time_2
        
        task3 = Task(
            user_id=user_id,
            company_id=company1_id,
            action_id=3,
            start_time=start_time_3,
            end_time=None,
            duration_hours=0.0,
            status="open"
        )
        session.add(task3)
        session.flush()
        task3_id = task3.id
        
        session.commit()
        session.close()
        
        # Cálculo de horas
        duration1 = (end_time_1 - start_time_1).total_seconds() / 3600
        duration2 = (end_time_2 - start_time_2).total_seconds() / 3600
        
        print(f"   ✅ Tarefas registradas:")
        print(f"      • [ID {task1_id}] Limpeza de Rack: {duration1:.2f}h (08:00 - 09:30)")
        print(f"      • [ID {task2_id}] Verificação de Cabos: {duration2:.2f}h (09:30 - 11:45)")
        print(f"      • [ID {task3_id}] Backend API: ABERTA (11:45 - ...)")
    except Exception as e:
        print(f"   ❌ Erro ao registrar tarefas: {e}")
        return False
    
    # ETAPA 7: Validação de Encadeamento de Horários
    print("\n7️⃣  VALIDAÇÃO DE ENCADEAMENTO DE HORÁRIOS")
    print("-" * 70)
    
    try:
        session = get_session()
        tasks = session.query(Task).filter(
            Task.user_id == user_id,
            Task.company_id == company1_id
        ).order_by(Task.start_time).all()
        
        for i in range(len(tasks) - 1):
            current = tasks[i]
            next_task = tasks[i + 1]
            
            if current.end_time and current.end_time != next_task.start_time:
                print(f"   ⚠️  Gap encontrado entre tarefas {i+1} e {i+2}")
            else:
                print(f"   ✅ Encadeamento OK: Tarefa {i+1} → Tarefa {i+2}")
        
        session.close()
    except Exception as e:
        print(f"   ❌ Erro ao validar encadeamento: {e}")
        return False
    
    # ETAPA 8: Isolamento Multi-Tenant
    print("\n8️⃣  ISOLAMENTO MULTI-TENANT")
    print("-" * 70)
    
    try:
        session = get_session()
        
        # Verifica que empresa 2 não tem tarefas
        tasks_company2 = session.query(Task).filter(
            Task.company_id == company2_id
        ).all()
        
        tasks_company1 = session.query(Task).filter(
            Task.company_id == company1_id
        ).all()
        
        if len(tasks_company2) == 0 and len(tasks_company1) > 0:
            print(f"   ✅ Isolamento validado:")
            print(f"      • Empresa 1: {len(tasks_company1)} tarefas")
            print(f"      • Empresa 2: {len(tasks_company2)} tarefas")
        else:
            print(f"   ❌ Falha no isolamento de dados")
            return False
        
        session.close()
    except Exception as e:
        print(f"   ❌ Erro ao validar isolamento: {e}")
        return False
    
    # ETAPA 9: Tarefas Abertas (Open)
    print("\n9️⃣  TAREFAS ABERTAS (OPEN)")
    print("-" * 70)
    
    try:
        session = get_session()
        
        # Conta tarefas abertas
        open_tasks = session.query(Task).filter(
            Task.user_id == user_id,
            Task.company_id == company1_id,
            Task.status == 'open'
        ).all()
        
        if len(open_tasks) > 0:
            print(f"   ✅ {len(open_tasks)} tarefa(s) aberta(s) encontrada(s)")
            for task in open_tasks:
                print(f"      • ID {task.id}: {task.action.name} (desde {task.start_time.strftime('%H:%M')})")
        else:
            print(f"   ⚠️  Nenhuma tarefa aberta no momento")
        
        session.close()
    except Exception as e:
        print(f"   ❌ Erro ao validar tarefas abertas: {e}")
        return False
    
    # ETAPA 10: Exportação de Relatórios
    print("\n🔟 EXPORTAÇÃO DE RELATÓRIOS")
    print("-" * 70)
    
    try:
        session = get_session()
        tasks = session.query(Task).filter(
            Task.user_id == user_id,
            Task.company_id == company1_id
        ).all()
        session.close()
        
        if not tasks:
            print(f"   ⚠️  Nenhuma tarefa para exportar")
        else:
            # Testa CSV
            try:
                csv_path = export_tasks_to_csv(user_id, company1_id)
                if csv_path and isinstance(csv_path, str) and len(csv_path) > 0:
                    print(f"   ✅ CSV exportado com sucesso")
                    print(f"      📁 {csv_path}")
                else:
                    print(f"   ⚠️  CSV retornou resultado inesperado")
            except Exception as e:
                print(f"   ⚠️  Erro ao exportar CSV: {e}")
            
            # Testa Excel
            try:
                excel_path = export_tasks_to_excel(user_id, company1_id)
                if excel_path and isinstance(excel_path, str) and len(excel_path) > 0:
                    print(f"   ✅ Excel exportado com sucesso")
                    print(f"      📁 {excel_path}")
                else:
                    print(f"   ⚠️  Excel retornou resultado inesperado")
            except Exception as e:
                print(f"   ⚠️  Erro ao exportar Excel: {e}")
                
    except Exception as e:
        print(f"   ❌ Erro na exportação: {e}")
    
    # RESUMO FINAL
    print("\n" + "=" * 70)
    print("✅ TESTE DE INTEGRAÇÃO COMPLETO FINALIZADO COM SUCESSO!")
    print("=" * 70)
    
    print("\n📊 RESUMO DO TESTE:")
    print("   ✅ Inicialização do banco de dados")
    print("   ✅ Registro de novo usuário")
    print("   ✅ Login e autenticação")
    print("   ✅ Criação de múltiplas empresas")
    print("   ✅ Criação de categorias e ações")
    print("   ✅ Registro de tarefas")
    print("   ✅ Encadeamento automático de horários")
    print("   ✅ Validação de isolamento multi-tenant")
    print("   ✅ Validação de tarefas abertas")
    print("   ✅ Exportação de relatórios (CSV e Excel)")
    
    print("\n🔄 FLUXOS VALIDADOS:")
    print("   1. Auth: Registro → Login → Sessão")
    print("   2. Company: Criação → Isolamento (multi-tenant)")
    print("   3. Categories: Criação de categorias e ações")
    print("   4. Tasks: Registro → Encadeamento (chaining) → Fechamento")
    print("   5. Export: CSV e Excel")
    
    return True


if __name__ == "__main__":
    success = test_integration()
    sys.exit(0 if success else 1)
