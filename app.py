"""
Dashboard profesional para métricas de GitHub Copilot.

Visualiza estadísticas de uso de Copilot en la organización,
con KPIs interactivos, gráficos de series de tiempo y tablas filtables.

Uso:
    streamlit run app.py

Autor: Santiago David Castro Medina | Aprendiz SENA | 2026
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
import logging

from utils import DataLoader, MetricsProcessor


# Configuración de la página
st.set_page_config(
    page_title="GitHub Copilot Metrics Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Configuración de logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# Estilos CSS personalizados
st.markdown("""
<style>
    [data-testid="stMetricValue"] {
        font-size: 28px;
    }
    
    .metric-card {
        background-color: #f0f2f6;
        padding: 15px;
        border-radius: 10px;
        border-left: 4px solid #1f77b4;
    }
    
    h1, h2 {
        color: #262730;
        margin-top: 20px;
        margin-bottom: 10px;
    }
    
    .section-divider {
        border-bottom: 2px solid #e0e0e0;
        margin: 30px 0;
    }
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def load_data():
    """Carga los datos del CSV (cached)."""
    return DataLoader.load_metrics()


def _save_to_history(df: pd.DataFrame, fecha: datetime):
    """Guarda los datos en el directorio histórico."""
    from pathlib import Path
    
    # Crear directorio de historial si no existe
    history_dir = Path("history")
    history_dir.mkdir(exist_ok=True)
    
    # Crear subdirectorio por año-mes
    year_month = fecha.strftime("%Y-%m")
    month_dir = history_dir / year_month
    month_dir.mkdir(exist_ok=True)
    
    # Guardar archivo con timestamp completo
    filename = month_dir / f"copilot_metrics_{fecha.strftime('%Y-%m-%d_%H%M%S')}.csv"
    df.to_csv(filename, index=False, encoding='utf-8')
    
    logger.info(f"Datos guardados en historial: {filename}")
    return filename


def render_header():
    """Renderiza el encabezado del dashboard."""
    col1, col2 = st.columns([1, 5])
    
    with col1:
        st.markdown("# 📊")
    
    with col2:
        st.markdown("""
        # GitHub Copilot Metrics Dashboard
        **Análisis en tiempo real del uso de GitHub Copilot en la organización**
        """)
    
    st.markdown("---")


def render_metrics_kpis(df: pd.DataFrame, kpis: dict):
    """Renderiza los KPIs principales."""
    st.markdown("## 📈 Indicadores Clave (KPIs)")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="📊 Total de Registros",
            value=f"{kpis.get('total_records', 0):,}",
            delta=None,
            help="Total de días con datos de métricas"
        )
    
    with col2:
        avg_active = kpis.get('avg_active_users', 0)
        st.metric(
            label="👥 Usuarios Activos (Promedio)",
            value=f"{avg_active:.1f}",
            delta=None,
            help="Promedio de usuarios activos por día"
        )
    
    with col3:
        max_active = kpis.get('max_active_users', 0)
        st.metric(
            label="📈 Usuarios Activos (Máximo)",
            value=f"{max_active:,.0f}",
            delta=None,
            help="Pico máximo de usuarios activos"
        )
    
    with col4:
        avg_engaged = kpis.get('avg_engaged_users', 0)
        st.metric(
            label="🚀 Usuarios Comprometidos (Promedio)",
            value=f"{avg_engaged:.1f}",
            delta=None,
            help="Promedio de usuarios que utilizan activamente Copilot"
        )
    
    st.markdown("---")


def render_timeseries_charts(df: pd.DataFrame, timeseries_data: dict):
    """Renderiza gráficos de series de tiempo."""
    st.markdown("## 📉 Tendencias Temporales")
    
    col1, col2 = st.columns(2)
    
    # Gráfico de usuarios activos
    if 'active_users' in timeseries_data and not timeseries_data['active_users'].empty:
        with col1:
            fig_active = px.line(
                timeseries_data['active_users'],
                x='Fecha',
                y='Usuarios Activos',
                title="Usuarios Activos por Fecha",
                markers=True,
                template="plotly_white"
            )
            fig_active.update_traces(
                line=dict(color='#1f77b4', width=2),
                marker=dict(size=4)
            )
            fig_active.update_layout(
                hovermode='x unified',
                height=400,
                xaxis_title="Fecha",
                yaxis_title="Cantidad de Usuarios"
            )
            st.plotly_chart(fig_active, use_container_width=True)
    
    # Gráfico de usuarios comprometidos
    if 'engaged_users' in timeseries_data and not timeseries_data['engaged_users'].empty:
        with col2:
            fig_engaged = px.line(
                timeseries_data['engaged_users'],
                x='Fecha',
                y='Usuarios Comprometidos',
                title="Usuarios Comprometidos por Fecha",
                markers=True,
                template="plotly_white"
            )
            fig_engaged.update_traces(
                line=dict(color='#2ca02c', width=2),
                marker=dict(size=4)
            )
            fig_engaged.update_layout(
                hovermode='x unified',
                height=400,
                xaxis_title="Fecha",
                yaxis_title="Cantidad de Usuarios"
            )
            st.plotly_chart(fig_engaged, use_container_width=True)
    
    st.markdown("---")


def render_data_table(df: pd.DataFrame):
    """Renderiza tabla interactiva de datos."""
    st.markdown("## 📋 Tabla de Datos Detallados")
    
    # Controles de filtrado
    col1, col2, col3 = st.columns(3)
    
    with col1:
        # Filtro por rango de fechas
        if 'date' in df.columns:
            min_date = df['date'].min()
            max_date = df['date'].max()
            
            date_range = st.date_input(
                "Rango de fechas",
                value=(min_date.date(), max_date.date()),
                min_value=min_date.date(),
                max_value=max_date.date()
            )
            
            if len(date_range) == 2:
                df_filtered = df[
                    (df['date'].dt.date >= date_range[0]) &
                    (df['date'].dt.date <= date_range[1])
                ]
            else:
                df_filtered = df
        else:
            df_filtered = df
    
    with col2:
        # Filtro por usuarios activos
        if 'total_active_users' in df.columns:
            min_users = st.number_input(
                "Mínimo de usuarios activos",
                min_value=0,
                value=0,
                step=1
            )
            df_filtered = df_filtered[df_filtered['total_active_users'] >= min_users]
    
    with col3:
        # Selector de columnas a mostrar
        columns_to_show = st.multiselect(
            "Selecciona columnas a mostrar",
            options=df.columns.tolist(),
            default=[col for col in ['date', 'total_active_users', 'total_engaged_users'] if col in df.columns],
            help="Elige qué columnas mostrar en la tabla"
        )
    
    # Mostrar tabla
    if columns_to_show:
        st.dataframe(
            df_filtered[columns_to_show],
            use_container_width=True,
            height=400,
            hide_index=False
        )
        
        st.caption(f"📌 Mostrando {len(df_filtered)} de {len(df)} registros")
    else:
        st.warning("⚠️ Por favor selecciona al menos una columna para mostrar")
    
    # Opción de descargar datos filtrados
    csv = df_filtered.to_csv(index=False)
    
    # Generar nombre con fecha y mes
    fecha_descarga = datetime.now()
    nombre_archivo = f"copilot_metrics_{fecha_descarga.strftime('%Y-%m_%B')}.csv"
    
    col_download, col_history = st.columns(2)
    
    with col_download:
        st.download_button(
            label="📥 Descargar datos filtrados (CSV)",
            data=csv,
            file_name=nombre_archivo,
            mime="text/csv",
            help="Descarga los datos filtrados como archivo CSV con fecha del mes"
        )
    
    with col_history:
        if st.button("💾 Guardar en Historial"):
            _save_to_history(df_filtered, fecha_descarga)
            st.success("✅ Datos guardados en historial!")
    
    st.markdown("---")


def render_metadata(metadata: dict):
    """Renderiza información de metadatos."""
    with st.expander("ℹ️ Información de los Datos"):
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Estadísticas Generales**")
            st.write(f"- **Filas:** {metadata['total_rows']:,}")
            st.write(f"- **Columnas:** {metadata['total_columns']}")
            if metadata['date_range']:
                start, end = metadata['date_range']
                st.write(f"- **Rango de fechas:** {start.date()} a {end.date()}")
            if metadata.get('last_update'):
                st.write(f"- **Última actualización:** {metadata['last_update']}")
        
        with col2:
            st.markdown("**Columnas Disponibles**")
            for i, col in enumerate(metadata['columns'], 1):
                dtype = metadata['data_types'].get(col, 'unknown')
                st.write(f"{i}. `{col}` ({dtype})")


def render_error_state(message: str):
    """Renderiza estado de error."""
    st.error(f"❌ Error: {message}")
    st.info("""
    **Solución:**
    1. Asegúrate de que existe el archivo `data/copilot_metrics.csv`
    2. Ejecuta primero `python copilot_metrics.py` para generar los datos
    3. Verifica que el archivo no esté vacío
    """)


def main():
    """Función principal del dashboard."""
    
    # Cargar datos
    df = load_data()
    
    # Renderizar header
    render_header()
    
    # Validar datos
    if df is None or df.empty:
        render_error_state("No se pudieron cargar los datos de métricas")
        return
    
    try:
        # Calcular KPIs y procesar datos
        kpis = MetricsProcessor.calculate_kpis(df)
        timeseries_data = MetricsProcessor.prepare_timeseries_data(df)
        metadata = MetricsProcessor.extract_metadata(df)
        
        # Renderizar componentes
        render_metrics_kpis(df, kpis)
        render_timeseries_charts(df, timeseries_data)
        render_data_table(df)
        render_metadata(metadata)
        
        # Footer
        st.markdown("---")
        st.markdown("""
        <div style='text-align: center; color: #888; font-size: 0.85em;'>
            <p>📊 Dashboard de Métricas de GitHub Copilot | Actualizado en tiempo real</p>
            <p>Para regenerar los datos ejecuta: <code>python copilot_metrics.py</code></p>
            <p style='margin-top: 20px; padding-top: 10px; border-top: 1px solid #ddd;'>
                👨‍💻 <strong>Hecho por:</strong> Santiago David Castro Medina | 🎓 Aprendiz SENA
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    except Exception as e:
        logger.error(f"Error en dashboard: {str(e)}")
        render_error_state(f"Error procesando datos: {str(e)}")


if __name__ == "__main__":
    main()
