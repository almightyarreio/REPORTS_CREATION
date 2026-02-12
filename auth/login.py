"""
Lógica de login de usuários
"""
from database import get_session
from database.models import User
from auth.hashing import verify_password


def authenticate_user(username: str, password: str) -> User or None:
    """
    Autentica um usuário comparando username e senha.
    
    Args:
        username (str): Nome de usuário
        password (str): Senha em texto plano
        
    Returns:
        User: Objeto do usuário se autenticado com sucesso
        None: Se credenciais inválidas
    """
    session = get_session()
    
    try:
        user = session.query(User).filter(User.username == username).first()
        
        if not user:
            return None
        
        if not verify_password(password, user.password_hash):
            return None
        
        return user
    
    except Exception as e:
        print(f"Erro ao autenticar usuário: {e}")
        return None
    
    finally:
        session.close()


def get_user_by_id(user_id: int) -> User or None:
    """
    Busca um usuário pelo ID.
    
    Args:
        user_id (int): ID do usuário
        
    Returns:
        User: Objeto do usuário ou None
    """
    session = get_session()
    
    try:
        user = session.query(User).filter(User.id == user_id).first()
        return user
    
    except Exception as e:
        print(f"Erro ao buscar usuário: {e}")
        return None
    
    finally:
        session.close()
