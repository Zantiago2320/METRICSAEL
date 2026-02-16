"""
Módulo de utilidades para el dashboard de métricas de GitHub Copilot.

Contiene funciones para cargar, validar y procesar los datos.

Autor: Santiago David Castro Medina | Aprendiz SENA | 2026
"""

import os
import logging
from pathlib import Path
from typing import Tuple, Optional
import pandas as pd


# Configuración de logging
logger = logging.getLogger(__name__)


class DataLoader:
    """Gestor de carga y validación de datos."""
    
    DEFAULT_CSV_PATH = "data/copilot_metrics.csv"
    
    @staticmethod
    def load_metrics(csv_path: str = DEFAULT_CSV_PATH) -> Optional[pd.DataFrame]:
        """
        Carga los datos de métricas desde un archivo CSV.
        
        Args:
            csv_path: Ruta del archivo CSV
            
        Returns:
            DataFrame con los datos o None si hay error
        """
        try:
            if not Path(csv_path).exists():
                raise FileNotFoundError(f"Archivo no encontrado: {csv_path}")
            
            df = pd.read_csv(csv_path)
            
            # Validar que el CSV tenga datos
            if df.empty:
                raise ValueError("El CSV está vacío")
            
            # Convertir columna date a datetime
            if 'date' in df.columns:
                df['date'] = pd.to_datetime(df['date'], errors='coerce')
                df = df.sort_values('date')
            
            logger.info(f"Datos cargados exitosamente: {len(df)} registros")
            return df
        
        except FileNotFoundError as e:
            logger.error(f"Error de archivo: {e}")
            return None
        except ValueError as e:
            logger.error(f"Error de validación: {e}")
            return None
        except Exception as e:
            logger.error(f"Error inesperado al cargar datos: {e}")
            return None


class MetricsProcessor:
    """Procesador de métricas para cálculos y transformaciones."""
    
    @staticmethod
    def calculate_kpis(df: pd.DataFrame) -> dict:
        """
        Calcula KPIs principales desde los datos.
        
        Args:
            df: DataFrame con métricas
            
        Returns:
            Diccionario con KPIs calculados
        """
        kpis = {}
        
        try:
            kpis['total_records'] = len(df)
            
            # Usuarios activos
            if 'total_active_users' in df.columns:
                kpis['avg_active_users'] = df['total_active_users'].mean()
                kpis['max_active_users'] = df['total_active_users'].max()
                kpis['min_active_users'] = df['total_active_users'].min()
            else:
                kpis['avg_active_users'] = 0
                kpis['max_active_users'] = 0
                kpis['min_active_users'] = 0
            
            # Usuarios comprometidos
            if 'total_engaged_users' in df.columns:
                kpis['avg_engaged_users'] = df['total_engaged_users'].mean()
                kpis['max_engaged_users'] = df['total_engaged_users'].max()
                kpis['min_engaged_users'] = df['total_engaged_users'].min()
            else:
                kpis['avg_engaged_users'] = 0
                kpis['max_engaged_users'] = 0
                kpis['min_engaged_users'] = 0
            
            return kpis
        
        except Exception as e:
            logger.error(f"Error al calcular KPIs: {e}")
            return {}
    
    @staticmethod
    def prepare_timeseries_data(df: pd.DataFrame) -> Tuple[Optional[pd.DataFrame], Optional[pd.DataFrame]]:
        """
        Prepara datos de series de tiempo para gráficos.
        
        Args:
            df: DataFrame original
            
        Returns:
            Tupla (datos_usuarios_activos, datos_usuarios_comprometidos)
        """
        try:
            result = {}
            
            # Series de usuarios activos
            if 'date' in df.columns and 'total_active_users' in df.columns:
                result['active_users'] = df[['date', 'total_active_users']].copy()
                result['active_users'].columns = ['Fecha', 'Usuarios Activos']
            
            # Series de usuarios comprometidos
            if 'date' in df.columns and 'total_engaged_users' in df.columns:
                result['engaged_users'] = df[['date', 'total_engaged_users']].copy()
                result['engaged_users'].columns = ['Fecha', 'Usuarios Comprometidos']
            
            return result
        
        except Exception as e:
            logger.error(f"Error al preparar series de tiempo: {e}")
            return {}
    
    @staticmethod
    def extract_metadata(df: pd.DataFrame) -> dict:
        """
        Extrae metadatos del DataFrame.
        
        Args:
            df: DataFrame
            
        Returns:
            Diccionario con metadatos
        """
        metadata = {
            'total_rows': len(df),
            'total_columns': len(df.columns),
            'columns': df.columns.tolist(),
            'date_range': None,
            'data_types': df.dtypes.to_dict()
        }
        
        if 'date' in df.columns:
            metadata['date_range'] = (df['date'].min(), df['date'].max())
        
        if 'fecha_consulta' in df.columns:
            metadata['last_update'] = df['fecha_consulta'].iloc[0] if len(df) > 0 else None
        
        return metadata
