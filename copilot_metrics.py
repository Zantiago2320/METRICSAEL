"""
Script para obtener métricas de GitHub Copilot de una organización.

Este script consume la API de GitHub para extraer métricas de Copilot
e exporta los datos a un archivo CSV.

Requisitos:
- GITHUB_TOKEN: Token de autenticación de GitHub (variable de entorno)
- GITHUB_ORG: Nombre de la organización (variable de entorno)

Autor: Santiago David Castro Medina | Aprendiz SENA | 2026
"""

import os
import sys
import logging
from datetime import datetime
from typing import Dict, Optional, Tuple
from pathlib import Path

import requests
import pandas as pd
from dotenv import load_dotenv

# Cargar variables de entorno desde .env
load_dotenv()


# Configuración de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('metrics_script.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class GitHubCopilotMetricsCollector:
    """
    Recopilador de métricas de GitHub Copilot.
    
    Maneja la conexión a la API de GitHub y la extracción de métricas.
    """
    
    # Configuración de la API
    BASE_URL = "https://api.github.com"
    API_VERSION = "2022-11-28"
    
    def __init__(self, token: str, org: str):
        """
        Inicializa el recopilador de métricas.
        
        Args:
            token: Token de autenticación de GitHub
            org: Nombre de la organización
            
        Raises:
            ValueError: Si token u org están vacíos
        """
        if not token or not org:
            raise ValueError("Token y organización son requeridos")
        
        self.token = token
        self.org = org
        self.session = requests.Session()
        self._setup_headers()
    
    def _setup_headers(self) -> None:
        """Configura los headers de autenticación para la sesión."""
        self.session.headers.update({
            "Authorization": f"Bearer {self.token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": self.API_VERSION,
            "User-Agent": "metrics-script"
        })
    
    def get_copilot_metrics(self) -> Optional[Dict]:
        """
        Obtiene las métricas de Copilot de la organización.
        
        Returns:
            Diccionario con los datos de la API o None si hay error
            
        Raises:
            requests.RequestException: Si hay error en la solicitud HTTP
        """
        endpoint = f"{self.BASE_URL}/orgs/{self.org}/copilot/metrics"
        
        try:
            logger.info(f"Solicitando métricas de Copilot para: {self.org}")
            response = self.session.get(endpoint, timeout=10)
            
            if response.status_code == 200:
                logger.info(f"Respuesta exitosa recibida (Status: 200)")
                return response.json()
            else:
                self._handle_error_response(response)
                return None
                
        except requests.RequestException as e:
            logger.error(f"Error en la solicitud HTTP: {str(e)}")
            raise
    
    def _handle_error_response(self, response: requests.Response) -> None:
        """
        Maneja respuestas de error de la API.
        
        Args:
            response: Objeto Response de requests
        """
        status_code = response.status_code
        error_msg = "Error desconocido"
        
        error_messages = {
            401: "No autorizado. Verifica el token de GitHub",
            403: "Acceso prohibido. Verifica los permisos del token",
            404: "Organización no encontrada",
            422: "Solicitud inválida. Verifica los parámetros",
            500: "Error interno del servidor de GitHub",
            503: "Servicio de GitHub no disponible"
        }
        
        error_msg = error_messages.get(status_code, error_msg)
        
        try:
            json_response = response.json()
            if 'message' in json_response:
                error_msg = f"{error_msg}. Detalles: {json_response['message']}"
        except ValueError:
            pass
        
        logger.error(f"Error HTTP {status_code}: {error_msg}")
    
    def close(self) -> None:
        """Cierra la sesión de requests."""
        self.session.close()
        logger.info("Sesión cerrada")


class MetricsProcessor:
    """Procesa y exporta las métricas obtenidas."""
    
    @staticmethod
    def create_dataframe(metrics_data: Dict) -> pd.DataFrame:
        """
        Crea un DataFrame con las métricas.
        
        Args:
            metrics_data: Diccionario con los datos de la API
            
        Returns:
            DataFrame con las métricas procesadas
        """
        # Normalizar la respuesta a formato tabular
        if isinstance(metrics_data, dict):
            # Si es un diccionario simple, convertirlo a lista con un elemento
            df = pd.DataFrame([metrics_data])
        else:
            # Si es una lista, convertir directamente
            df = pd.DataFrame(metrics_data)
        
        return df
    
    @staticmethod
    def add_query_date(df: pd.DataFrame) -> pd.DataFrame:
        """
        Añade una columna con la fecha de consulta.
        
        Args:
            df: DataFrame original
            
        Returns:
            DataFrame con la columna fecha_consulta agregada
        """
        df['fecha_consulta'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        return df
    
    @staticmethod
    def save_to_csv(df: pd.DataFrame, output_path: str = 'copilot_metrics.csv') -> str:
        """
        Guarda el DataFrame en un archivo CSV.
        
        Args:
            df: DataFrame a guardar
            output_path: Ruta del archivo de salida
            
        Returns:
            Ruta del archivo guardado
            
        Raises:
            IOError: Si hay error al escribir el archivo
        """
        try:
            df.to_csv(output_path, index=False, encoding='utf-8')
            logger.info(f"Métricas guardadas en: {output_path}")
            logger.info(f"Total de registros: {len(df)}")
            logger.info(f"Columnas: {', '.join(df.columns.tolist())}")
            return output_path
        except IOError as e:
            logger.error(f"Error al guardar el archivo CSV: {str(e)}")
            raise


def load_environment_variables() -> Tuple[Optional[str], Optional[str]]:
    """
    Carga las variables de entorno requeridas.
    
    Returns:
        Tupla (token, organización) o (None, None) si faltan variables
    """
    token = os.getenv('GITHUB_TOKEN')
    org = os.getenv('GITHUB_ORG')
    
    if not token:
        logger.error("Variable de entorno GITHUB_TOKEN no configurada")
    
    if not org:
        logger.error("Variable de entorno GITHUB_ORG no configurada")
    
    return token, org


def main() -> int:
    """
    Función principal del script.
    
    Returns:
        Código de salida (0 si éxito, 1 si error)
    """
    logger.info("=" * 60)
    logger.info("Iniciando recopilación de métricas de GitHub Copilot")
    logger.info("=" * 60)
    
    # Cargar variables de entorno
    token, org = load_environment_variables()
    
    if not token or not org:
        logger.error("No se pueden cargar las variables de entorno requeridas")
        return 1
    
    try:
        # Recopilar métricas
        collector = GitHubCopilotMetricsCollector(token, org)
        metrics_data = collector.get_copilot_metrics()
        collector.close()
        
        if metrics_data is None:
            logger.error("No se pudieron obtener las métricas")
            return 1
        
        # Procesar datos
        df = MetricsProcessor.create_dataframe(metrics_data)
        df = MetricsProcessor.add_query_date(df)
        
        # Guardar resultados
        output_file = MetricsProcessor.save_to_csv(df)
        
        logger.info("=" * 60)
        logger.info("Proceso completado exitosamente")
        logger.info("=" * 60)
        
        return 0
    
    except Exception as e:
        logger.error(f"Error no previsto: {str(e)}", exc_info=True)
        return 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
