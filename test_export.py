"""
Teste de Exportação de Relatórios
Valida CSV, Excel e PDF
Execute com: python test_export.py
"""
import sys
import os
from datetime import datetime
from database import init_db, get_session
from database.models import User, Company, Category, Action, Task
from auth.register import create_user
from reports.export import export_tasks_to_csv, export_tasks_to_excel, export_tasks_to_pdf


def setup_test_data():
    """Configura dados de teste"""
    session = get_session()
    
    # Cria usuário
    user = User(
        username="exporttest",
        email="exporttest@test.com",
        password_hash="dummy",
        created_at=datetime.now()
    )
    session.add(user)
    session.flush()
    user_id = user.id
    
    # Cria empresa
    company = Company(
        name="Export Test Company",
        owner_id=user_id
    )
    session.add(company)
    session.flush()
    company_id = company.id
    
    # Cria categoria e ações
    category = Category(
        name="Testing",
        company_id=company_id
    )
    session.add(category)
    session.flush()
    
    action = Action(
        name="Export Test Action",
        category_id=category.id
    )
    session.add(action)
    session.flush()
    action_id = action.id
    
    # Cria algumas tarefas
    today = datetime.now().date()
    
    task1 = Task(
        user_id=user_id,
        company_id=company_id,
        action_id=action_id,
        start_time=datetime.combine(today, datetime.min.time()).replace(hour=8, minute=0),
        end_time=datetime.combine(today, datetime.min.time()).replace(hour=10, minute=0),
        duration_hours=2.0,
        status="closed"
    )
    session.add(task1)
    
    task2 = Task(
        user_id=user_id,
        company_id=company_id,
        action_id=action_id,
        start_time=datetime.combine(today, datetime.min.time()).replace(hour=10, minute=0),
        end_time=datetime.combine(today, datetime.min.time()).replace(hour=12, minute=30),
        duration_hours=2.5,
        status="closed"
    )
    session.add(task2)
    
    session.commit()
    session.close()
    
    return user_id, company_id


def test_csv_export(user_id, company_id):
    """Testa exportação CSV"""
    print("\n📄 TESTANDO EXPORTAÇÃO CSV")
    print("-" * 70)
    
    try:
        csv_content = export_tasks_to_csv(user_id, company_id)
        
        if not csv_content:
            print("   ❌ CSV retornou vazio")
            return False
        
        # Valida conteúdo
        lines = csv_content.strip().split('\n')
        
        if len(lines) < 2:
            print("   ❌ CSV com conteúdo insuficiente")
            return False
        
        # Verifica cabeçalho
        header = lines[0]
        expected_cols = ["Data", "Hora Início", "Hora Fim", "Categoria", "Ação", "Duração", "Status"]
        
        for col in expected_cols:
            if col not in header:
                print(f"   ❌ Coluna '{col}' não encontrada no cabeçalho")
                return False
        
        # Salva arquivo
        output_file = "teste_export.csv"
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(csv_content)
        
        file_size = os.path.getsize(output_file)
        
        print(f"   ✅ CSV exportado com sucesso")
        print(f"      📁 {output_file}")
        print(f"      📊 Tamanho: {file_size} bytes")
        print(f"      📈 Linhas: {len(lines)}")
        print(f"\n   Prévia do conteúdo:")
        print("   " + "-" * 66)
        for line in lines[:5]:
            print(f"   {line}")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Erro ao exportar CSV: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_excel_export(user_id, company_id):
    """Testa exportação Excel"""
    print("\n📊 TESTANDO EXPORTAÇÃO EXCEL")
    print("-" * 70)
    
    try:
        excel_content = export_tasks_to_excel(user_id, company_id)
        
        if not excel_content:
            print("   ❌ Excel retornou vazio ou None")
            return False
        
        # Salva arquivo
        output_file = "teste_export.xlsx"
        
        # excel_content pode ser um Workbook ou bytes
        if hasattr(excel_content, 'save'):
            # É um Workbook (openpyxl)
            excel_content.save(output_file)
        elif isinstance(excel_content, bytes):
            # É bytes
            with open(output_file, 'wb') as f:
                f.write(excel_content)
        else:
            print(f"   ⚠️  Tipo inesperado: {type(excel_content)}")
            return False
        
        if not os.path.exists(output_file):
            print(f"   ❌ Arquivo Excel não foi criado")
            return False
        
        file_size = os.path.getsize(output_file)
        
        print(f"   ✅ Excel exportado com sucesso")
        print(f"      📁 {output_file}")
        print(f"      📊 Tamanho: {file_size} bytes")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Erro ao exportar Excel: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_pdf_export(user_id, company_id):
    """Testa exportação PDF"""
    print("\n📄 TESTANDO EXPORTAÇÃO PDF")
    print("-" * 70)
    
    try:
        pdf_content = export_tasks_to_pdf(user_id, company_id)
        
        if not pdf_content:
            print("   ❌ PDF retornou vazio ou None")
            return False
        
        # Salva arquivo
        output_file = "teste_export.pdf"
        
        if isinstance(pdf_content, bytes):
            with open(output_file, 'wb') as f:
                f.write(pdf_content)
        else:
            print(f"   ⚠️  Tipo inesperado: {type(pdf_content)}")
            return False
        
        if not os.path.exists(output_file):
            print(f"   ❌ Arquivo PDF não foi criado")
            return False
        
        file_size = os.path.getsize(output_file)
        
        print(f"   ✅ PDF exportado com sucesso")
        print(f"      📁 {output_file}")
        print(f"      📊 Tamanho: {file_size} bytes")
        
        return True
        
    except Exception as e:
        print(f"   ⚠️  Aviso ao exportar PDF: {e}")
        print(f"      (Pode estar faltando reportlab)")
        return False


def test_exports():
    """Testa todos os tipos de exportação"""
    print("=" * 70)
    print("📊 TESTE DE EXPORTAÇÃO DE RELATÓRIOS")
    print("=" * 70)
    
    # Inicializa banco
    print("\n🔧 Preparando ambiente...")
    try:
        init_db()
        user_id, company_id = setup_test_data()
        print(f"✅ Dados de teste criados (User ID: {user_id}, Company ID: {company_id})")
    except Exception as e:
        print(f"❌ Erro ao preparar teste: {e}")
        return False
    
    # Testa exports
    results = {
        "CSV": test_csv_export(user_id, company_id),
        "Excel": test_excel_export(user_id, company_id),
        "PDF": test_pdf_export(user_id, company_id)
    }
    
    # Resumo
    print("\n" + "=" * 70)
    print("📋 RESUMO DOS TESTES DE EXPORTAÇÃO")
    print("=" * 70)
    
    for export_type, success in results.items():
        status = "✅" if success else "❌"
        print(f"{status} {export_type}")
    
    # Arquivos gerados
    print("\n📁 Arquivos Gerados:")
    files = ["teste_export.csv", "teste_export.xlsx", "teste_export.pdf"]
    for file in files:
        if os.path.exists(file):
            size = os.path.getsize(file)
            print(f"   ✅ {file} ({size} bytes)")
        else:
            print(f"   ❌ {file} (não gerado)")
    
    success_count = sum(1 for v in results.values() if v)
    print(f"\n{success_count}/3 exportações bem-sucedidas!")
    
    return all(results.values())


if __name__ == "__main__":
    # Limpa banco antes
    if os.path.exists("data/app.db"):
        os.remove("data/app.db")
        print("✅ Database anterior removido\n")
    
    success = test_exports()
    sys.exit(0 if success else 1)
