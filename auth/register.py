"""
Lógica de registro de novos usuários
"""
from database import get_session
from database.models import User
from auth.hashing import hash_password


def user_exists(username: str, email: str) -> bool:
    """
    Verifica se um usuário já existe no banco de dados.
    
    Args:
        username (str): Nome de usuário
        email (str): Email do usuário
        
    Returns:
        bool: True se existe, False caso contrário
    """
    session = get_session()
    
    try:
        user = session.query(User).filter(
            (User.username == username) | (User.email == email)
        ).first()
        
        return user is not None
    
    except Exception as e:
        print(f"Erro ao verificar usuário existente: {e}")
        return False
    
    finally:
        session.close()


def create_user(username: str, email: str, password: str) -> User or None:
    """
    Cria um novo usuário no banco de dados.
    
    Args:
        username (str): Nome de usuário (único)
        email (str): Email (único)
        password (str): Senha em texto plano
        
    Returns:
        User: Objeto do usuário criado
        None: Se houver erro na criação
    """
    # Validações básicas
    if not username or len(username) < 3:
        print("Nome de usuário deve ter no mínimo 3 caracteres")
        return None
    
    if not email or "@" not in email:
        print("Email inválido")
        return None
    
    if not password or len(password) < 6:
        print("Senha deve ter no mínimo 6 caracteres")
        return None
    
    if user_exists(username, email):
        print("Usuário ou email já existe")
        return None
    
    session = get_session()
    
    try:
        # Hash da senha
        password_hash = hash_password(password)
        
        # Criar novo usuário
        new_user = User(
            username=username,
            email=email,
            password_hash=password_hash
        )
        
        session.add(new_user)
        session.commit()
        session.refresh(new_user)
        
        return new_user
    
    except Exception as e:
        session.rollback()
        print(f"Erro ao criar usuário: {e}")
        return None
    
    finally:
        session.close()
