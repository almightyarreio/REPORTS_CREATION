"""
Exportação de relatórios em PDF e Excel
"""
import io
from datetime import datetime
from database.models import Task, Action, Category
from reports.logic import get_tasks_of_day, total_hours_of_day
from utils.time_utils import format_datetime, hours_to_string


def export_tasks_to_pdf(user_id: int, company_id: int, date_: datetime = None):
    """
    Exporta tarefas para PDF (usando reportlab).
    
    Args:
        user_id (int): ID do usuário
        company_id (int): ID da empresa
        date_ (datetime): Data (usa hoje se None)
        
    Returns:
        bytes: Conteúdo do arquivo PDF em bytes
    """
    try:
        from reportlab.lib.pagesizes import letter, A4
        from reportlab.lib import colors
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
        from reportlab.lib.units import inch
    except ImportError:
        print("reportlab não está instalado. Use: pip install reportlab")
        return None
    
    if date_ is None:
        date_ = datetime.now()
    
    tasks = get_tasks_of_day(user_id, company_id, date_)
    total = total_hours_of_day(user_id, company_id, date_)
    
    # Cria PDF em memória
    output = io.BytesIO()
    doc = SimpleDocTemplate(output, pagesize=A4)
    
    # Define estilos
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=16,
        textColor=colors.HexColor('#1F4788'),
        spaceAfter=30
    )
    
    # Monta elementos
    elements = []
    
    # Título
    title = Paragraph(f"📋 Relatório de Atividades - {date_.strftime('%d/%m/%Y')}", title_style)
    elements.append(title)
    elements.append(Spacer(1, 0.2*inch))
    
    # Dados da tabela
    table_data = [
        ["Data", "Hora Início", "Hora Fim", "Categoria", "Ação", "Duração (h)", "Status"]
    ]
    
    for task in tasks:
        category_name = task.action.category.name if task.action and task.action.category else "N/A"
        action_name = task.action.name if task.action else "N/A"
        
        table_data.append([
            date_.strftime("%d/%m/%Y"),
            task.start_time.strftime("%H:%M") if task.start_time else "",
            task.end_time.strftime("%H:%M") if task.end_time else "",
            category_name,
            action_name,
            f"{task.duration_hours}",
            task.status
        ])
    
    # Adiciona linha de total
    table_data.append(["", "", "", "", "TOTAL", str(total), ""])
    
    # Cria tabela
    table = Table(table_data, colWidths=[1.1*inch, 1.1*inch, 1.1*inch, 1.3*inch, 1.3*inch, 1*inch, 0.8*inch])
    
    # Estilo da tabela
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4472C4')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -2), colors.beige),
        ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#FFC000')),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    
    elements.append(table)
    
    # Gera PDF
    doc.build(elements)
    output.seek(0)
    
    return output.getvalue()


def export_tasks_to_csv(user_id: int, company_id: int, date_: datetime = None) -> str:
    """
    Exporta tarefas para CSV.
    
    Args:
        user_id (int): ID do usuário
        company_id (int): ID da empresa
        date_ (datetime): Data (usa hoje se None)
        
    Returns:
        str: Conteúdo CSV
    """
    if date_ is None:
        date_ = datetime.now()
    
    tasks = get_tasks_of_day(user_id, company_id, date_)
    
    # Cabeçalho
    csv_content = "Data,Hora Início,Hora Fim,Categoria,Ação,Duração (horas),Status\n"
    
    # Linhas
    for task in tasks:
        category_name = task.action.category.name if task.action and task.action.category else "N/A"
        action_name = task.action.name if task.action else "N/A"
        
        csv_content += (
            f"{format_datetime(task.created_at)},"
            f"{format_datetime(task.start_time)},"
            f"{format_datetime(task.end_time)},"
            f"\"{category_name}\","
            f"\"{action_name}\","
            f"{task.duration_hours},"
            f"{task.status}\n"
        )
    
    # Total
    total = total_hours_of_day(user_id, company_id, date_)
    csv_content += f"\nTotal,,,,,{total}h,\n"
    
    return csv_content


def export_tasks_to_excel(user_id: int, company_id: int, date_: datetime = None):
    """
    Exporta tarefas para Excel (usando openpyxl).
    
    Args:
        user_id (int): ID do usuário
        company_id (int): ID da empresa
        date_ (datetime): Data (usa hoje se None)
        
    Returns:
        bytes: Conteúdo do arquivo Excel em bytes
    """
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    except ImportError:
        print("openpyxl não está instalado. Use: pip install openpyxl")
        return None
    
    if date_ is None:
        date_ = datetime.now()
    
    tasks = get_tasks_of_day(user_id, company_id, date_)
    
    # Cria workbook
    wb = Workbook()
    ws = wb.active
    ws.title = "Relatório"
    
    # Define largura das colunas
    ws.column_dimensions['A'].width = 15
    ws.column_dimensions['B'].width = 12
    ws.column_dimensions['C'].width = 12
    ws.column_dimensions['D'].width = 20
    ws.column_dimensions['E'].width = 25
    ws.column_dimensions['F'].width = 15
    ws.column_dimensions['G'].width = 12
    
    # Estilos
    header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF")
    center_alignment = Alignment(horizontal="center", vertical="center")
    border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    
    # Cabeçalho
    headers = ["Data", "Hora Início", "Hora Fim", "Categoria", "Ação", "Duração (horas)", "Status"]
    ws.append(headers)
    
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = center_alignment
        cell.border = border
    
    # Dados
    for task in tasks:
        category_name = task.action.category.name if task.action and task.action.category else "N/A"
        action_name = task.action.name if task.action else "N/A"
        
        row = [
            date_.strftime("%d/%m/%Y"),
            task.start_time.strftime("%H:%M") if task.start_time else "",
            task.end_time.strftime("%H:%M") if task.end_time else "",
            category_name,
            action_name,
            f"{task.duration_hours}",
            task.status
        ]
        
        ws.append(row)
        
        # Aplica borda e alinhamento
        for cell in ws[ws.max_row]:
            cell.border = border
            if ws.max_row % 2 == 0:
                cell.fill = PatternFill(start_color="E7E6E6", end_color="E7E6E6", fill_type="solid")
    
    # Total
    total = total_hours_of_day(user_id, company_id, date_)
    total_row = ws.max_row + 2
    ws[f"A{total_row}"] = "TOTAL"
    ws[f"F{total_row}"] = total
    
    ws[f"A{total_row}"].font = Font(bold=True)
    ws[f"F{total_row}"].font = Font(bold=True)
    ws[f"A{total_row}"].fill = PatternFill(start_color="FFC000", end_color="FFC000", fill_type="solid")
    ws[f"F{total_row}"].fill = PatternFill(start_color="FFC000", end_color="FFC000", fill_type="solid")
    
    # Salva em memória
    output = io.BytesIO()
    wb.save(output)
    output.seek(0)
    
    return output.getvalue()


def generate_summary(user_id: int, company_id: int, date_: datetime = None) -> dict:
    """
    Gera um sumário do dia.
    
    Args:
        user_id (int): ID do usuário
        company_id (int): ID da empresa
        date_ (datetime): Data (usa hoje se None)
        
    Returns:
        dict: Sumário com estatísticas
    """
    if date_ is None:
        date_ = datetime.now()
    
    tasks = get_tasks_of_day(user_id, company_id, date_)
    
    closed_tasks = [t for t in tasks if t.status == "closed"]
    open_tasks = [t for t in tasks if t.status in ["open", "pending"]]
    
    total_hours = sum(t.duration_hours for t in closed_tasks)
    
    return {
        "date": date_.strftime("%d/%m/%Y"),
        "total_tasks": len(tasks),
        "closed_tasks": len(closed_tasks),
        "open_tasks": len(open_tasks),
        "total_hours": round(total_hours, 2),
        "total_hours_formatted": hours_to_string(total_hours),
        "tasks": tasks
    }
