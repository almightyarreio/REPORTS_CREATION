"""
Script de teste para validar o módulo de autenticação
Execute com: python test_auth.py
"""
import sys
from database import init_db
from auth.register import create_user
from auth.login import authenticate_user, get_user_by_id


def test_auth():
    """Testa o módulo de autenticação"""
    print("=" * 60)
    print("🧪 TESTES DO MÓDULO DE AUTENTICAÇÃO")
    print("=" * 60)
    
    # Inicializa o banco
    print("\n1️⃣  Inicializando banco de dados...")
    try:
        init_db()
        print("✅ Banco de dados inicializado com sucesso!")
    except Exception as e:
        print(f"❌ Erro ao inicializar banco: {e}")
        return False
    
    # Testa criação de usuário
    print("\n2️⃣  Testando criação de usuário...")
    try:
        user = create_user("testuser", "test@example.com", "password123")
        if user:
            print(f"✅ Usuário criado: {user.username} (ID: {user.id})")
            user_id = user.id
        else:
            print("❌ Falha ao criar usuário")
            return False
    except Exception as e:
        print(f"❌ Erro ao criar usuário: {e}")
        return False
    
    # Testa validação de usuário duplicado
    print("\n3️⃣  Testando validação de usuário duplicado...")
    try:
        user_dup = create_user("testuser", "test2@example.com", "password123")
        if user_dup is None:
            print("✅ Sistema corretamente rejeitou usuário duplicado")
        else:
            print("❌ Sistema permitiu usuário duplicado")
            return False
    except Exception as e:
        print(f"❌ Erro: {e}")
        return False
    
    # Testa autenticação com senha correta
    print("\n4️⃣  Testando autenticação com senha correta...")
    try:
        auth_user = authenticate_user("testuser", "password123")
        if auth_user and auth_user.id == user_id:
            print(f"✅ Autenticação bem-sucedida: {auth_user.username}")
        else:
            print("❌ Falha na autenticação")
            return False
    except Exception as e:
        print(f"❌ Erro na autenticação: {e}")
        return False
    
    # Testa autenticação com senha incorreta
    print("\n5️⃣  Testando rejeição de senha incorreta...")
    try:
        auth_user = authenticate_user("testuser", "wrongpassword")
        if auth_user is None:
            print("✅ Sistema corretamente rejeitou senha incorreta")
        else:
            print("❌ Sistema permitiu senha incorreta")
            return False
    except Exception as e:
        print(f"❌ Erro: {e}")
        return False
    
    # Testa busca de usuário por ID
    print("\n6️⃣  Testando busca de usuário por ID...")
    try:
        found_user = get_user_by_id(user_id)
        if found_user and found_user.username == "testuser":
            print(f"✅ Usuário encontrado: {found_user.username}")
        else:
            print("❌ Usuário não encontrado")
            return False
    except Exception as e:
        print(f"❌ Erro: {e}")
        return False
    
    print("\n" + "=" * 60)
    print("✅ TODOS OS TESTES PASSARAM!")
    print("=" * 60)
    return True


if __name__ == "__main__":
    success = test_auth()
    sys.exit(0 if success else 1)
