"""
Script para limpar o banco de dados de testes
Remova este arquivo em produção!
"""
import os
from pathlib import Path

def clean_database():
    """Remove o arquivo do banco de dados SQLite"""
    # Tenta remover em vários locais possíveis
    db_paths = [
        "reports.db",
        "data/reports.db",
        "/tmp/reports.db",
        os.path.expanduser("~/reports.db")
    ]
    
    removed = False
    for db_path in db_paths:
        if os.path.exists(db_path):
            try:
                os.remove(db_path)
                print(f"✅ Banco removido: {db_path}")
                removed = True
            except Exception as e:
                print(f"❌ Erro ao remover {db_path}: {e}")
    
    # Verifica se há arquivos no diretório data/
    data_dir = Path("data")
    if data_dir.exists():
        for file in data_dir.glob("*.db"):
            try:
                os.remove(file)
                print(f"✅ Banco removido: {file}")
                removed = True
            except Exception as e:
                print(f"❌ Erro ao remover {file}: {e}")
    
    if not removed:
        print("⚠️  Nenhum banco de dados encontrado")
    else:
        print("\n✅ Banco de dados limpo com sucesso!")

if __name__ == "__main__":
    print("=" * 60)
    print("🗑️  LIMPANDO BANCO DE DADOS")
    print("=" * 60)
    clean_database()
