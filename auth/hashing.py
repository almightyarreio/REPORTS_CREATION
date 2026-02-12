"""
Módulo para hashing e verificação de senhas utilizando bcrypt
"""
import bcrypt


def hash_password(password: str) -> str:
    """
    Encrypta uma senha usando bcrypt.
    
    Args:
        password (str): Senha em texto plano
        
    Returns:
        str: Senha criptografada (hash)
    """
    if not password or not isinstance(password, str):
        raise ValueError("Senha deve ser uma string válida")
    
    salt = bcrypt.gensalt(rounds=12)
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')


def verify_password(password: str, hashed_password: str) -> bool:
    """
    Verifica se a senha corresponde ao hash armazenado.
    
    Args:
        password (str): Senha em texto plano
        hashed_password (str): Hash armazenado no banco
        
    Returns:
        bool: True se a senha corresponde, False caso contrário
    """
    if not password or not hashed_password:
        return False
    
    try:
        return bcrypt.checkpw(password.encode('utf-8'), hashed_password.encode('utf-8'))
    except Exception as e:
        print(f"Erro ao verificar senha: {e}")
        return False
