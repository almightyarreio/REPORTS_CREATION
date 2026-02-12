"""
Script para criar usuário ADMIN padrão e dados iniciais
Execute com: python create_admin_user.py
"""
import sys
from database import init_db, get_session
from database.models import User, Company, Category, Action
from auth.hashing import hash_password
from datetime import datetime


def create_admin_user():
    """Cria usuário admin com dados padrão para testes do frontend"""
    
    print("=" * 60)
    print("👤 CRIANDO USUÁRIO ADMIN E DADOS INICIAIS")
    print("=" * 60)
    
    # Inicializa banco
    print("\n1️⃣  Inicializando banco de dados...")
    try:
        init_db()
        print("✅ Banco de dados pronto!")
    except Exception as e:
        print(f"❌ Erro ao inicializar banco: {e}")
        return False
    
    session = get_session()
    
    try:
        # Verifica se admin já existe
        print("\n2️⃣  Verificando se admin já existe...")
        existing_admin = session.query(User).filter(User.username == "admin").first()
        if existing_admin:
            print("⚠️  Usuário 'admin' já existe no banco!")
            session.close()
            print_admin_credentials()
            return True
        
        # Cria usuário admin
        print("\n3️⃣  Criando usuário admin...")
        admin_user = User(
            username="admin",
            email="admin@reports.com",
            password_hash=hash_password("admin@123"),
            created_at=datetime.utcnow()
        )
        session.add(admin_user)
        session.flush()  # Para obter o ID antes de commit
        admin_id = admin_user.id
        print(f"✅ Usuário 'admin' criado! (ID: {admin_id})")
        
        # Cria empresa padrão
        print("\n4️⃣  Criando empresa padrão...")
        company = Company(
            name="Empresa Demo",
            owner_id=admin_id,
            created_at=datetime.utcnow()
        )
        session.add(company)
        session.flush()
        company_id = company.id
        print(f"✅ Empresa 'Empresa Demo' criada! (ID: {company_id})")
        
        # Cria categorias padrão
        print("\n5️⃣  Criando categorias padrão...")
        categories_data = [
            "Desenvolvimento",
            "Testes",
            "Reuniões",
            "Documentação",
            "Suporte"
        ]
        
        categories = []
        for cat_name in categories_data:
            category = Category(
                name=cat_name,
                company_id=company_id,
                created_at=datetime.utcnow()
            )
            session.add(category)
            session.flush()
            categories.append(category)
            print(f"   ✅ Categoria '{cat_name}' criada")
        
        # Cria ações padrão
        print("\n6️⃣  Criando ações padrão...")
        actions_data = {
            "Desenvolvimento": [
                "Coding",
                "Code Review",
                "Debug",
                "Refatoração"
            ],
            "Testes": [
                "Teste Manual",
                "Teste Automatizado",
                "QA"
            ],
            "Reuniões": [
                "Daily",
                "Sprint Planning",
                "Retrospectiva",
                "Checkpoint"
            ],
            "Documentação": [
                "Documentar Código",
                "Escrever README",
                "API Docs"
            ],
            "Suporte": [
                "Atender Cliente",
                "Suporte Técnico"
            ]
        }
        
        for category in categories:
            actions_list = actions_data.get(category.name, [])
            for action_name in actions_list:
                action = Action(
                    name=action_name,
                    category_id=category.id,
                    created_at=datetime.utcnow()
                )
                session.add(action)
                session.flush()
                print(f"   ✅ Ação '{category.name} > {action_name}' criada")
        
        # Commit final
        session.commit()
        print("\n" + "=" * 60)
        print("✅ SETUP COMPLETO COM SUCESSO!")
        print("=" * 60)
        
        print_admin_credentials()
        return True
        
    except Exception as e:
        session.rollback()
        print(f"\n❌ Erro during setup: {e}")
        return False
    finally:
        session.close()


def print_admin_credentials():
    """Exibe as credenciais padrão"""
    print("\n" + "📋 CREDENCIAIS PADRÃO".center(60))
    print("-" * 60)
    print(f"{'Usuário:':<20} admin")
    print(f"{'Senha:':<20} admin@123")
    print(f"{'Email:':<20} admin@reports.com")
    print("-" * 60)
    print("\n🚀 Você pode agora fazer login na aplicação!\n")


if __name__ == "__main__":
    success = create_admin_user()
    sys.exit(0 if success else 1)
