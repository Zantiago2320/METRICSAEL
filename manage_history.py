"""
Script para visualizar el historial de métricas descargadas.

Muestra todos los archivos guardados en el directorio 'history'.

Autor: Santiago David Castro Medina | Aprendiz SENA | 2026
"""

import pandas as pd
from pathlib import Path
from datetime import datetime


def show_history():
    """Muestra el historial de descargas."""
    history_dir = Path("history")
    
    if not history_dir.exists():
        print("📁 No hay historial aún. Guarda datos desde el dashboard!")
        return
    
    print("\n" + "=" * 80)
    print("📊 HISTORIAL DE MÉTRICAS DESCARGADAS")
    print("=" * 80 + "\n")
    
    csv_files = list(history_dir.rglob("*.csv"))
    
    if not csv_files:
        print("📁 El directorio está vacío")
        return
    
    # Agrupar por mes
    by_month = {}
    for csv_file in sorted(csv_files, reverse=True):
        month_dir = csv_file.parent.name
        if month_dir not in by_month:
            by_month[month_dir] = []
        by_month[month_dir].append(csv_file)
    
    total_files = 0
    for month in sorted(by_month.keys(), reverse=True):
        print(f"📅 {month}")
        print("-" * 80)
        
        for csv_file in sorted(by_month[month], reverse=True):
            size = csv_file.stat().st_size
            mod_time = datetime.fromtimestamp(csv_file.stat().st_mtime)
            records = len(pd.read_csv(csv_file)) if csv_file.stat().st_size > 0 else 0
            
            print(f"  • {csv_file.name:<50} {size:>10,} bytes  ({records} registros)")
            total_files += 1
        
        print()
    
    print("=" * 80)
    print(f"Total de archivos en historial: {total_files}")
    print("=" * 80 + "\n")


def cleanup_history(months_to_keep=6):
    """Limpia el historial manteniendo solo los últimos N meses."""
    history_dir = Path("history")
    
    if not history_dir.exists():
        print("📁 No hay historial que limpiar")
        return
    
    from datetime import datetime, timedelta
    
    cutoff_date = datetime.now() - timedelta(days=30 * months_to_keep)
    deleted = 0
    
    for csv_file in history_dir.rglob("*.csv"):
        mod_time = datetime.fromtimestamp(csv_file.stat().st_mtime)
        if mod_time < cutoff_date:
            csv_file.unlink()
            deleted += 1
            print(f"🗑️  Eliminado: {csv_file.name}")
    
    # Limpiar directorios vacíos
    for month_dir in history_dir.iterdir():
        if month_dir.is_dir() and not list(month_dir.glob("*.csv")):
            month_dir.rmdir()
    
    print(f"\n✅ Se eliminaron {deleted} archivos antiguos")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "cleanup":
        months = int(sys.argv[2]) if len(sys.argv) > 2 else 6
        cleanup_history(months)
    else:
        show_history()
