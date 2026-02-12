"""
Lógica de cálculo de horas, encadeamento de atividades e rollover
"""
from datetime import datetime, timedelta
from sqlalchemy.orm import joinedload
from database import get_session
from database.models import Task, Action
from utils.time_utils import minutes_to_hours, is_same_day


def create_task(user_id: int, company_id: int, action_id: int, 
                duration_minutes: float, start_time: datetime = None) -> Task or None:
    """
    Cria uma nova tarefa/atividade com cálculo automático de horas.
    
    Args:
        user_id (int): ID do usuário
        company_id (int): ID da empresa
        action_id (int): ID da ação
        duration_minutes (float): Duração em minutos
        start_time (datetime): Horário de início (opcional, usa última tarefa)
        
    Returns:
        Task: Objeto da tarefa criada
        None: Se houver erro
    """
    if duration_minutes <= 0:
        print("Duração deve ser maior que 0")
        return None
    
    session = get_session()
    
    try:
        # Se não forneceu start_time, tenta usar o fim da última tarefa do dia
        if start_time is None:
            last_task = get_last_task_of_day(user_id, company_id)
            
            if last_task and last_task.end_time:
                start_time = last_task.end_time
            else:
                # Se não houver tarefa anterior, usa agora
                start_time = datetime.now().replace(second=0, microsecond=0)
        
        # Calcula horário final
        end_time = start_time + timedelta(minutes=duration_minutes)
        
        # Converte para horas
        duration_hours = minutes_to_hours(duration_minutes)
        
        # Cria a tarefa
        task = Task(
            user_id=user_id,
            company_id=company_id,
            action_id=action_id,
            start_time=start_time,
            end_time=end_time,
            duration_hours=duration_hours,
            status="open"  # Começa como "open" (aberta)
        )
        
        session.add(task)
        session.commit()
        session.refresh(task)
        
        return task
    
    except Exception as e:
        session.rollback()
        print(f"Erro ao criar tarefa: {e}")
        return None
    
    finally:
        session.close()


def get_last_task_of_day(user_id: int, company_id: int) -> Task or None:
    """
    Obtém a última tarefa do dia atual.
    
    Args:
        user_id (int): ID do usuário
        company_id (int): ID da empresa
        
    Returns:
        Task: Última tarefa do dia
        None: Se não houver tarefas
    """
    session = get_session()
    
    try:
        today = datetime.now().date()
        
        last_task = session.query(Task).filter(
            Task.user_id == user_id,
            Task.company_id == company_id,
            Task.created_at >= datetime.combine(today, datetime.min.time()),
            Task.created_at <= datetime.combine(today, datetime.max.time())
        ).order_by(Task.end_time.desc()).first()
        
        return last_task
    
    except Exception as e:
        print(f"Erro ao buscar última tarefa: {e}")
        return None
    
    finally:
        session.close()


def close_task(task_id: int) -> bool:
    """
    Fecha uma tarefa (muda status de "open" para "closed").
    
    Args:
        task_id (int): ID da tarefa
        
    Returns:
        bool: True se fechado com sucesso
    """
    session = get_session()
    
    try:
        task = session.query(Task).filter(Task.id == task_id).first()
        
        if not task:
            return False
        
        task.status = "closed"
        session.commit()
        
        return True
    
    except Exception as e:
        session.rollback()
        print(f"Erro ao fechar tarefa: {e}")
        return False
    
    finally:
        session.close()


def reopen_task(task_id: int) -> bool:
    """
    Reabre uma tarefa fechada.
    
    Args:
        task_id (int): ID da tarefa
        
    Returns:
        bool: True se reaberto com sucesso
    """
    session = get_session()
    
    try:
        task = session.query(Task).filter(Task.id == task_id).first()
        
        if not task:
            return False
        
        task.status = "open"
        session.commit()
        
        return True
    
    except Exception as e:
        session.rollback()
        print(f"Erro ao reabrir tarefa: {e}")
        return False
    
    finally:
        session.close()


def get_tasks_of_day(user_id: int, company_id: int, date_: datetime = None) -> list:
    """
    Obtém todas as tarefas de um dia específico.
    
    Args:
        user_id (int): ID do usuário
        company_id (int): ID da empresa
        date_ (datetime): Data (uso hoje se None)
        
    Returns:
        list: Lista de tarefas do dia
    """
    if date_ is None:
        date_ = datetime.now()
    
    session = get_session()
    
    try:
        start_of_day = datetime.combine(date_.date(), datetime.min.time())
        end_of_day = datetime.combine(date_.date(), datetime.max.time())
        
        tasks = session.query(Task).options(
            joinedload(Task.action).joinedload(Action.category)
        ).filter(
            Task.user_id == user_id,
            Task.company_id == company_id,
            Task.start_time >= start_of_day,
            Task.start_time <= end_of_day
        ).order_by(Task.start_time).all()
        
        return tasks
    
    except Exception as e:
        print(f"Erro ao buscar tarefas do dia: {e}")
        return []
    
    finally:
        session.close()


def get_open_tasks(user_id: int, company_id: int) -> list:
    """
    Obtém todas as tarefas abertas (não fechadas).
    
    Args:
        user_id (int): ID do usuário
        company_id (int): ID da empresa
        
    Returns:
        list: Lista de tarefas abertas
    """
    session = get_session()
    
    try:
        open_tasks = session.query(Task).filter(
            Task.user_id == user_id,
            Task.company_id == company_id,
            Task.status.in_(["pending", "open"])
        ).order_by(Task.created_at.desc()).all()
        
        return open_tasks
    
    except Exception as e:
        print(f"Erro ao buscar tarefas abertas: {e}")
        return []
    
    finally:
        session.close()


def total_hours_of_day(user_id: int, company_id: int, date_: datetime = None) -> float:
    """
    Calcula o total de horas trabalhadas em um dia.
    
    Args:
        user_id (int): ID do usuário
        company_id (int): ID da empresa
        date_ (datetime): Data (usa hoje se None)
        
    Returns:
        float: Total de horas
    """
    tasks = get_tasks_of_day(user_id, company_id, date_)
    
    # Soma apenas tarefas fechadas
    total = sum(task.duration_hours for task in tasks if task.status == "closed")
    
    return round(total, 2)


def rollover_open_tasks(user_id: int, company_id: int) -> int:
    """
    Move tarefas abertas do dia anterior para hoje (rollover).
    
    Chamado automaticamente quando o usuário faz login em um novo dia.
    
    Args:
        user_id (int): ID do usuário
        company_id (int): ID da empresa
        
    Returns:
        int: Quantidade de tarefas movidas
    """
    session = get_session()
    count = 0
    
    try:
        # Busca tarefas abertas (pendentes de fechamento)
        open_tasks = session.query(Task).filter(
            Task.user_id == user_id,
            Task.company_id == company_id,
            Task.status.in_(["pending", "open"])
        ).all()
        
        today = datetime.now().date()
        Tomorrow = today + timedelta(days=1)
        
        for task in open_tasks:
            # Se a tarefa não é de hoje, move para hoje
            if task.created_at.date() < today:
                # Atualiza a data de criação para hoje
                task.created_at = datetime.combine(
                    today,
                    task.created_at.time()
                )
                count += 1
        
        if count > 0:
            session.commit()
        
        return count
    
    except Exception as e:
        session.rollback()
        print(f"Erro ao fazer rollover: {e}")
        return 0
    
    finally:
        session.close()


def delete_task(task_id: int) -> bool:
    """
    Deleta uma tarefa.
    
    Args:
        task_id (int): ID da tarefa
        
    Returns:
        bool: True se deletado com sucesso
    """
    session = get_session()
    
    try:
        task = session.query(Task).filter(Task.id == task_id).first()
        
        if not task:
            return False
        
        session.delete(task)
        session.commit()
        
        return True
    
    except Exception as e:
        session.rollback()
        print(f"Erro ao deletar tarefa: {e}")
        return False
    
    finally:
        session.close()
