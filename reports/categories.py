"""
Gerenciamento de Categorias e Ações
"""
from database import get_session
from database.models import Category, Action, Company


def create_category(company_id: int, name: str) -> Category or None:
    """
    Cria uma nova categoria de atividades.
    
    Args:
        company_id (int): ID da empresa
        name (str): Nome da categoria
        
    Returns:
        Category: Objeto da categoria criada
        None: Se houver erro
    """
    if not name or len(name.strip()) == 0:
        print("Nome da categoria não pode estar vazio")
        return None
    
    session = get_session()
    
    try:
        category = Category(name=name.strip(), company_id=company_id)
        session.add(category)
        session.commit()
        session.refresh(category)
        
        return category
    
    except Exception as e:
        session.rollback()
        print(f"Erro ao criar categoria: {e}")
        return None
    
    finally:
        session.close()


def get_categories(company_id: int) -> list:
    """
    Obtém todas as categorias de uma empresa.
    
    Args:
        company_id (int): ID da empresa
        
    Returns:
        list: Lista de categorias
    """
    session = get_session()
    
    try:
        categories = session.query(Category).filter(
            Category.company_id == company_id
        ).all()
        return categories
    
    except Exception as e:
        print(f"Erro ao buscar categorias: {e}")
        return []
    
    finally:
        session.close()


def get_category_by_id(category_id: int) -> Category or None:
    """
    Obtém uma categoria pelo ID.
    
    Args:
        category_id (int): ID da categoria
        
    Returns:
        Category: Objeto da categoria ou None
    """
    session = get_session()
    
    try:
        category = session.query(Category).filter(
            Category.id == category_id
        ).first()
        return category
    
    except Exception as e:
        print(f"Erro ao buscar categoria: {e}")
        return None
    
    finally:
        session.close()


def delete_category(category_id: int) -> bool:
    """
    Deleta uma categoria (e suas ações vinculadas).
    
    Args:
        category_id (int): ID da categoria
        
    Returns:
        bool: True se deletado com sucesso
    """
    session = get_session()
    
    try:
        category = session.query(Category).filter(
            Category.id == category_id
        ).first()
        
        if not category:
            return False
        
        # Deleta ações vinculadas
        session.query(Action).filter(
            Action.category_id == category_id
        ).delete()
        
        # Deleta categoria
        session.delete(category)
        session.commit()
        
        return True
    
    except Exception as e:
        session.rollback()
        print(f"Erro ao deletar categoria: {e}")
        return False
    
    finally:
        session.close()


def create_action(category_id: int, name: str) -> Action or None:
    """
    Cria uma nova ação dentro de uma categoria.
    
    Args:
        category_id (int): ID da categoria
        name (str): Nome da ação
        
    Returns:
        Action: Objeto da ação criada
        None: Se houver erro
    """
    if not name or len(name.strip()) == 0:
        print("Nome da ação não pode estar vazio")
        return None
    
    session = get_session()
    
    try:
        action = Action(name=name.strip(), category_id=category_id)
        session.add(action)
        session.commit()
        session.refresh(action)
        
        return action
    
    except Exception as e:
        session.rollback()
        print(f"Erro ao criar ação: {e}")
        return None
    
    finally:
        session.close()


def get_actions(category_id: int) -> list:
    """
    Obtém todas as ações de uma categoria.
    
    Args:
        category_id (int): ID da categoria
        
    Returns:
        list: Lista de ações
    """
    session = get_session()
    
    try:
        actions = session.query(Action).filter(
            Action.category_id == category_id
        ).all()
        return actions
    
    except Exception as e:
        print(f"Erro ao buscar ações: {e}")
        return []
    
    finally:
        session.close()


def get_action_by_id(action_id: int) -> Action or None:
    """
    Obtém uma ação pelo ID.
    
    Args:
        action_id (int): ID da ação
        
    Returns:
        Action: Objeto da ação ou None
    """
    session = get_session()
    
    try:
        action = session.query(Action).filter(
            Action.id == action_id
        ).first()
        return action
    
    except Exception as e:
        print(f"Erro ao buscar ação: {e}")
        return None
    
    finally:
        session.close()


def delete_action(action_id: int) -> bool:
    """
    Deleta uma ação.
    
    Args:
        action_id (int): ID da ação
        
    Returns:
        bool: True se deletado com sucesso
    """
    session = get_session()
    
    try:
        action = session.query(Action).filter(
            Action.id == action_id
        ).first()
        
        if not action:
            return False
        
        session.delete(action)
        session.commit()
        
        return True
    
    except Exception as e:
        session.rollback()
        print(f"Erro ao deletar ação: {e}")
        return False
    
    finally:
        session.close()
