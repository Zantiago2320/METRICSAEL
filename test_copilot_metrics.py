"""
Tests unitarios para GitHub Copilot Metrics Collector

Ejecutar con: python -m pytest test_copilot_metrics.py -v
"""

import os
import sys
import json
import pytest
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock
import pandas as pd

# Importar módulos a testear
from copilot_metrics import (
    GitHubCopilotMetricsCollector,
    MetricsProcessor,
    load_environment_variables
)


class TestLoadEnvironmentVariables:
    """Tests para la carga de variables de entorno"""
    
    def test_variables_presentes(self, monkeypatch):
        """Test cuando las variables están configuradas"""
        monkeypatch.setenv('GITHUB_TOKEN', 'test_token_123')
        monkeypatch.setenv('GITHUB_ORG', 'test_org')
        
        token, org = load_environment_variables()
        assert token == 'test_token_123'
        assert org == 'test_org'
    
    def test_variable_faltante(self, monkeypatch):
        """Test cuando falta una variable"""
        monkeypatch.delenv('GITHUB_TOKEN', raising=False)
        monkeypatch.setenv('GITHUB_ORG', 'test_org')
        
        token, org = load_environment_variables()
        assert token is None
        assert org == 'test_org'
    
    def test_todas_las_variables_faltantes(self, monkeypatch):
        """Test cuando no hay variables"""
        monkeypatch.delenv('GITHUB_TOKEN', raising=False)
        monkeypatch.delenv('GITHUB_ORG', raising=False)
        
        token, org = load_environment_variables()
        assert token is None
        assert org is None


class TestGitHubCopilotMetricsCollector:
    """Tests para el recopilador de métricas"""
    
    def test_inicializacion_valida(self):
        """Test de inicialización con parámetros válidos"""
        collector = GitHubCopilotMetricsCollector('token_123', 'org_test')
        assert collector.token == 'token_123'
        assert collector.org == 'org_test'
        collector.close()
    
    def test_inicializacion_token_vacio(self):
        """Test cuando el token está vacío"""
        with pytest.raises(ValueError):
            GitHubCopilotMetricsCollector('', 'org_test')
    
    def test_inicializacion_org_vacio(self):
        """Test cuando la organización está vacía"""
        with pytest.raises(ValueError):
            GitHubCopilotMetricsCollector('token_123', '')
    
    @patch('copilot_metrics.requests.Session.get')
    def test_request_exitosa(self, mock_get):
        """Test cuando la solicitud es exitosa"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'total_active_users': 50,
            'total_copilot_seat_management_activations': 45
        }
        mock_get.return_value = mock_response
        
        collector = GitHubCopilotMetricsCollector('token_123', 'test_org')
        result = collector.get_copilot_metrics()
        collector.close()
        
        assert result is not None
        assert result['total_active_users'] == 50
    
    @patch('copilot_metrics.requests.Session.get')
    def test_request_no_autorizado(self, mock_get):
        """Test cuando falta autorización (401)"""
        mock_response = Mock()
        mock_response.status_code = 401
        mock_response.json.return_value = {'message': 'Bad credentials'}
        mock_get.return_value = mock_response
        
        collector = GitHubCopilotMetricsCollector('token_invalido', 'test_org')
        result = collector.get_copilot_metrics()
        collector.close()
        
        assert result is None
    
    @patch('copilot_metrics.requests.Session.get')
    def test_request_organizacion_no_encontrada(self, mock_get):
        """Test cuando la organización no existe (404)"""
        mock_response = Mock()
        mock_response.status_code = 404
        mock_response.json.return_value = {'message': 'Not Found'}
        mock_get.return_value = mock_response
        
        collector = GitHubCopilotMetricsCollector('token_123', 'org_inexistente')
        result = collector.get_copilot_metrics()
        collector.close()
        
        assert result is None
    
    @patch('copilot_metrics.requests.Session.get')
    def test_timeout_request(self, mock_get):
        """Test cuando hay timeout en la solicitud"""
        import requests
        mock_get.side_effect = requests.Timeout("Connection timeout")
        
        collector = GitHubCopilotMetricsCollector('token_123', 'test_org')
        
        with pytest.raises(requests.Timeout):
            collector.get_copilot_metrics()
        
        collector.close()


class TestMetricsProcessor:
    """Tests para el procesador de métricas"""
    
    def test_create_dataframe_dict(self):
        """Test creación de DataFrame desde diccionario"""
        data = {
            'total_active_users': 50,
            'total_copilot_seat_management_activations': 45
        }
        
        df = MetricsProcessor.create_dataframe(data)
        
        assert isinstance(df, pd.DataFrame)
        assert len(df) == 1
        assert df.iloc[0]['total_active_users'] == 50
    
    def test_create_dataframe_list(self):
        """Test creación de DataFrame desde lista"""
        data = [
            {'date': '2024-01-01', 'usage': 100},
            {'date': '2024-01-02', 'usage': 120}
        ]
        
        df = MetricsProcessor.create_dataframe(data)
        
        assert isinstance(df, pd.DataFrame)
        assert len(df) == 2
    
    def test_add_query_date(self):
        """Test agregación de fecha de consulta"""
        df = pd.DataFrame([{'metric': 'value'}])
        df_with_date = MetricsProcessor.add_query_date(df)
        
        assert 'fecha_consulta' in df_with_date.columns
        assert df_with_date['fecha_consulta'].iloc[0] is not None
    
    def test_save_to_csv(self, tmp_path):
        """Test guardado a CSV"""
        df = pd.DataFrame({
            'col1': [1, 2, 3],
            'col2': ['a', 'b', 'c']
        })
        
        output_file = tmp_path / 'test_metrics.csv'
        result = MetricsProcessor.save_to_csv(df, str(output_file))
        
        assert Path(result).exists()
        
        # Verificar contenido
        read_df = pd.read_csv(output_file)
        assert len(read_df) == 3
        assert 'col1' in read_df.columns
    
    def test_save_to_csv_default_filename(self, tmp_path):
        """Test guardado sin especificar nombre de archivo"""
        df = pd.DataFrame({'col1': [1, 2]})
        
        # Cambiar directorio temporal
        original_cwd = os.getcwd()
        try:
            os.chdir(tmp_path)
            MetricsProcessor.save_to_csv(df)
            assert (tmp_path / 'copilot_metrics.csv').exists()
        finally:
            os.chdir(original_cwd)


class TestIntegracionCompleta:
    """Tests de integración completa"""
    
    @patch('copilot_metrics.requests.Session.get')
    def test_flujo_completo(self, mock_get, tmp_path):
        """Test del flujo completo de recopilación y guardado"""
        # Configurar mock de respuesta
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = [
            {
                'date': '2024-01-01',
                'total_active_users': 50,
                'total_copilot_seat_management_activations': 45
            }
        ]
        mock_get.return_value = mock_response
        
        # Ejecutar proceso
        collector = GitHubCopilotMetricsCollector('token_123', 'test_org')
        metrics_data = collector.get_copilot_metrics()
        collector.close()
        
        assert metrics_data is not None
        
        # Procesar datos
        df = MetricsProcessor.create_dataframe(metrics_data)
        df = MetricsProcessor.add_query_date(df)
        
        # Guardar
        output_file = tmp_path / 'metrics.csv'
        MetricsProcessor.save_to_csv(df, str(output_file))
        
        # Verificar resultado
        assert output_file.exists()
        result_df = pd.read_csv(output_file)
        assert 'fecha_consulta' in result_df.columns
        assert result_df.iloc[0]['total_active_users'] == 50


class TestValidaciones:
    """Tests de validaciones y casos límite"""
    
    def test_respuesta_vacia(self):
        """Test cuando la API devuelve una respuesta vacía"""
        df = MetricsProcessor.create_dataframe([])
        assert isinstance(df, pd.DataFrame)
        assert len(df) == 0
    
    def test_datos_con_valores_nulos(self):
        """Test con valores nulos en los datos"""
        data = {
            'field1': 'value1',
            'field2': None,
            'field3': ''
        }
        
        df = MetricsProcessor.create_dataframe(data)
        df = MetricsProcessor.add_query_date(df)
        
        assert 'field2' in df.columns
        assert 'field3' in df.columns
        assert 'fecha_consulta' in df.columns


# Configuración de pytest

@pytest.fixture
def cleanup_env(monkeypatch):
    """Fixture para limpiar variables de entorno después de cada test"""
    yield
    monkeypatch.delenv('GITHUB_TOKEN', raising=False)
    monkeypatch.delenv('GITHUB_ORG', raising=False)


if __name__ == '__main__':
    pytest.main([__file__, '-v', '--tb=short'])
