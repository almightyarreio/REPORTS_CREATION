"""
Script de teste para validar o CRUD de usuários
Execute com: python test_user.py
"""
import sys
from database import init_db, get_session
from database.models import User
from auth.register import create_user, user_exists
from auth.login import authenticate_user, get_user_by_id
from auth.hashing import hash_password, verify_password


def clean_test_users():
    """Limpa usuários de teste antes de começar"""
    try:
        session = get_session()
        test_usernames = ["testuser123", "adminuser", "authtest", "ab", "validuser", "other_user"]
        
        for username in test_usernames:
            session.query(User).filter(User.username == username).delete()
        
        session.commit()
        session.close()
    except Exception as e:
        print(f"⚠️  Erro ao limpar usuários de teste: {e}")


def test_user_crud():
    """Testa todas as operações CRUD de usuários"""
    print("=" * 60)
    print("🧪 TESTES DO CRUD DE USUÁRIOS")
    print("=" * 60)
    
    # Limpa usuários de teste anteriores
    print("\n🗑️  Limpando usuários de teste anteriores...")
    clean_test_users()
    print("✅ Limpeza concluída!")
    
    # Inicializa o banco
    print("\n1️⃣  Inicializando banco de dados...")
    try:
        init_db()
        print("✅ Banco de dados inicializado!")
    except Exception as e:
        print(f"❌ Erro ao inicializar banco: {e}")
        return False
    
    # CREATE: Testa criação de usuário
    print("\n2️⃣  Testando CREATE (criar usuário)...")
    try:
        user = create_user("testuser123", "test@example.com", "securepass123")
        if user and user.id:
            print(f"✅ Usuário criado:")
            print(f"   • ID: {user.id}")
            print(f"   • Username: {user.username}")
            print(f"   • Email: {user.email}")
            user_id = user.id
        else:
            print("❌ Falha ao criar usuário")
            return False
    except Exception as e:
        print(f"❌ Erro no CREATE: {e}")
        return False
    
    # READ: Testa busca de usuário por ID
    print("\n3️⃣  Testando READ (buscar usuário por ID)...")
    try:
        found_user = get_user_by_id(user_id)
        if found_user and found_user.username == "testuser123":
            print(f"✅ Usuário encontrado:")
            print(f"   • ID: {found_user.id}")
            print(f"   • Username: {found_user.username}")
            print(f"   • Email: {found_user.email}")
            print(f"   • Criado em: {found_user.created_at}")
        else:
            print("❌ Usuário não encontrado")
            return False
    except Exception as e:
        print(f"❌ Erro no READ: {e}")
        return False
    
    # UPDATE: Testa atualização de usuário
    print("\n4️⃣  Testando UPDATE (atualizar usuário)...")
    try:
        session = get_session()
        user_to_update = session.query(User).filter(User.id == user_id).first()
        
        if user_to_update:
            user_to_update.email = "newemail@example.com"
            session.commit()
            session.refresh(user_to_update)
            
            if user_to_update.email == "newemail@example.com":
                print(f"✅ Usuário atualizado:")
                print(f"   • Email anterior: test@example.com")
                print(f"   • Email novo: {user_to_update.email}")
            else:
                print("❌ Falha ao atualizar email")
                return False
        else:
            print("❌ Usuário não encontrado para atualização")
            return False
        
        session.close()
    except Exception as e:
        print(f"❌ Erro no UPDATE: {e}")
        return False
    
    # DELETE: Testa deleção de usuário
    print("\n5️⃣  Testando DELETE (deletar usuário)...")
    try:
        session = get_session()
        user_to_delete = session.query(User).filter(User.id == user_id).first()
        
        if user_to_delete:
            session.delete(user_to_delete)
            session.commit()
            
            # Verifica se foi deletado
            deleted_user = session.query(User).filter(User.id == user_id).first()
            if deleted_user is None:
                print(f"✅ Usuário deletado com sucesso (ID: {user_id})")
            else:
                print("❌ Falha ao deletar usuário")
                return False
        else:
            print("❌ Usuário não encontrado para deleção")
            return False
        
        session.close()
    except Exception as e:
        print(f"❌ Erro no DELETE: {e}")
        return False
    
    # TESTES ADICIONAIS DE VALIDAÇÃO
    print("\n6️⃣  Testando validações de usuário duplicado...")
    try:
        # Cria um novo usuário
        user1 = create_user("adminuser", "admin@example.com", "password123")
        
        # Tenta criar outro com mesmo username
        user_dup_name = create_user("adminuser", "other@example.com", "password123")
        if user_dup_name is None:
            print("✅ Sistema corretamente rejeitou username duplicado")
        else:
            print("❌ Sistema permitiu username duplicado")
            return False
        
        # Tenta criar outro com mesmo email
        user_dup_email = create_user("other_user", "admin@example.com", "password123")
        if user_dup_email is None:
            print("✅ Sistema corretamente rejeitou email duplicado")
        else:
            print("❌ Sistema permitiu email duplicado")
            return False
        
        # Limpa: deleta o usuário criado
        session = get_session()
        session.query(User).filter(User.username == "adminuser").delete()
        session.commit()
        session.close()
        
    except Exception as e:
        print(f"❌ Erro na validação: {e}")
        return False
    
    # TESTES DE HASH DE SENHA
    print("\n7️⃣  Testando hash e verificação de senha...")
    try:
        password = "mySecurePassword123"
        hashed = hash_password(password)
        
        # Verifica se o hash é válido
        if verify_password(password, hashed):
            print("✅ Hash de senha funciona corretamente")
            print(f"   • Senha original: {password}")
            print(f"   • Senha hasheada: {hashed[:30]}...")
        else:
            print("❌ Falha na verificação de hash")
            return False
        
        # Tenta verificar com senha errada
        if verify_password("wrongpassword", hashed):
            print("❌ Sistema verificou senha incorreta")
            return False
        else:
            print("✅ Sistema corretamente rejeitou senha incorreta")
        
    except Exception as e:
        print(f"❌ Erro no teste de hash: {e}")
        return False
    
    # TESTE DE AUTENTICAÇÃO
    print("\n8️⃣  Testando autenticação de usuário...")
    try:
        # Cria usuário para teste
        auth_user = create_user("authtest", "authtest@example.com", "testpass123")
        
        # Autentica com senha correta
        authenticated = authenticate_user("authtest", "testpass123")
        if authenticated and authenticated.id == auth_user.id:
            print("✅ Autenticação bem-sucedida com senha correta")
        else:
            print("❌ Falha na autenticação com senha correta")
            return False
        
        # Tenta autenticar com senha incorreta
        wrong_auth = authenticate_user("authtest", "wrongpassword")
        if wrong_auth is None:
            print("✅ Sistema corretamente rejeitou senha incorreta")
        else:
            print("❌ Sistema permitiu autenticação com senha errada")
            return False
        
        # Tenta autenticar usuário inexistente
        no_user = authenticate_user("nonexistent", "password123")
        if no_user is None:
            print("✅ Sistema corretamente rejeitou usuário inexistente")
        else:
            print("❌ Sistema retornou usuário inexistente")
            return False
        
        # Limpa: deleta o usuário de teste
        session = get_session()
        session.query(User).filter(User.username == "authtest").delete()
        session.commit()
        session.close()
        
    except Exception as e:
        print(f"❌ Erro no teste de autenticação: {e}")
        return False
    
    # TESTE DE VALIDAÇÃO DE ENTRADA
    print("\n9️⃣  Testando validação de entrada...")
    try:
        # Username muito curto
        invalid_user = create_user("ab", "test@example.com", "password123")
        if invalid_user is None:
            print("✅ Sistema rejeitou username muito curto")
        else:
            print("❌ Sistema permitiu username muito curto")
            return False
        
        # Email inválido
        invalid_email = create_user("validuser", "invalidemail", "password123")
        if invalid_email is None:
            print("✅ Sistema rejeitou email inválido")
        else:
            print("❌ Sistema permitiu email inválido")
            return False
        
        # Senha muito curta
        invalid_pass = create_user("validuser", "valid@example.com", "1234")
        if invalid_pass is None:
            print("✅ Sistema rejeitou senha muito curta")
        else:
            print("❌ Sistema permitiu senha muito curta")
            return False
        
    except Exception as e:
        print(f"❌ Erro na validação de entrada: {e}")
        return False
    
    print("\n" + "=" * 60)
    print("✅ TODOS OS TESTES DO CRUD PASSARAM!")
    print("=" * 60)
    print("\n📊 Resumo de Operações Testadas:")
    print("   ✅ CREATE: Criar novo usuário")
    print("   ✅ READ: Buscar usuário por ID")
    print("   ✅ UPDATE: Atualizar dados de usuário")
    print("   ✅ DELETE: Deletar usuário")
    print("   ✅ Validações de duplicação")
    print("   ✅ Hash e verificação de senha")
    print("   ✅ Autenticação de usuário")
    print("   ✅ Validação de entrada")
    
    return True


if __name__ == "__main__":
    success = test_user_crud()
    sys.exit(0 if success else 1)
