"""
Operações CRUD para banco de dados
"""
from database import get_session
from database.models import Company, User


def get_user_companies(user_id: int) -> list:
    """
    Obtém todas as empresas de um usuário.
    
    Args:
        user_id (int): ID do usuário
        
    Returns:
        list: Lista de empresas
    """
    session = get_session()
    
    try:
        companies = session.query(Company).filter(
            Company.owner_id == user_id
        ).all()
        return companies
    
    except Exception as e:
        print(f"Erro ao buscar empresas: {e}")
        return []
    
    finally:
        session.close()


def get_company_by_id(company_id: int) -> Company or None:
    """
    Obtém uma empresa pelo ID.
    
    Args:
        company_id (int): ID da empresa
        
    Returns:
        Company: Objeto da empresa ou None
    """
    session = get_session()
    
    try:
        company = session.query(Company).filter(
            Company.id == company_id
        ).first()
        return company
    
    except Exception as e:
        print(f"Erro ao buscar empresa: {e}")
        return None
    
    finally:
        session.close()
