"""
Utilitários para formatação e cálculo de tempo
"""
from datetime import datetime, timedelta


def format_time(dt: datetime) -> str:
    """
    Formata uma datetime em formato legível (HH:MM).
    
    Args:
        dt (datetime): Data/hora a formatar
        
    Returns:
        str: Tempo formatado (ex: "14:30")
    """
    if not dt:
        return "N/A"
    return dt.strftime("%H:%M")


def format_date(dt: datetime) -> str:
    """
    Formata uma datetime em formato de data legível (DD/MM/YYYY).
    
    Args:
        dt (datetime): Data/hora a formatar
        
    Returns:
        str: Data formatada (ex: "10/02/2026")
    """
    if not dt:
        return "N/A"
    return dt.strftime("%d/%m/%Y")


def format_datetime(dt: datetime) -> str:
    """
    Formata uma datetime completa (DD/MM/YYYY HH:MM).
    
    Args:
        dt (datetime): Data/hora a formatar
        
    Returns:
        str: DateTime formatada (ex: "10/02/2026 14:30")
    """
    if not dt:
        return "N/A"
    return dt.strftime("%d/%m/%Y %H:%M")


def hours_to_string(hours: float) -> str:
    """
    Converte horas em formato legível (HH:MM).
    
    Args:
        hours (float): Quantidade de horas (ex: 1.5)
        
    Returns:
        str: Formato legível (ex: "1h 30m")
    """
    if not hours or hours <= 0:
        return "0h 0m"
    
    int_hours = int(hours)
    minutes = int((hours - int_hours) * 60)
    
    return f"{int_hours}h {minutes}m"


def minutes_to_hours(minutes: float) -> float:
    """
    Converte minutos em horas.
    
    Args:
        minutes (float): Quantidade de minutos
        
    Returns:
        float: Quantidade em horas
    """
    return minutes / 60


def hours_to_minutes(hours: float) -> float:
    """
    Converte horas em minutos.
    
    Args:
        hours (float): Quantidade de horas
        
    Returns:
        float: Quantidade em minutos
    """
    return hours * 60


def calculate_next_time(current_time: datetime, minutes: float) -> datetime:
    """
    Calcula o horário final adicionando minutos ao horário atual.
    
    Args:
        current_time (datetime): Horário inicial
        minutes (float): Minutos a adicionar
        
    Returns:
        datetime: Novo horário (inicial + minutos)
    """
    if not current_time:
        return None
    
    return current_time + timedelta(minutes=minutes)


def is_same_day(date1: datetime, date2: datetime) -> bool:
    """
    Verifica se duas datas são o mesmo dia.
    
    Args:
        date1 (datetime): Primeira data
        date2 (datetime): Segunda data
        
    Returns:
        bool: True se são o mesmo dia
    """
    if not date1 or not date2:
        return False
    
    return date1.date() == date2.date()
