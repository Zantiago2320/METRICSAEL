# 📊 GitHub Copilot Metrics Dashboard

## Qué hice

Creé un sistema para **recopilar y visualizar métricas de uso de GitHub Copilot** en mi organización (AportesEnLineaDEV).

Necesitaba saber cuántas personas usan Copilot, cuán activos están y cómo evoluciona el uso con el tiempo. No encontré un dashboard listo, así que lo construí yo.

## Cómo funciona

### 1. Recopilación de datos (`copilot_metrics.py`)
Cada vez que ejecuto el script, se conecta a la API de GitHub y trae las métricas de Copilot de mi organización:
- Usuarios activos
- Usuarios comprometidos
- Aceptación de sugerencias
- Datos detallados por tipo de uso (IDE, web, PRs, etc.)

Los datos se guardan en `data/copilot_metrics.csv` con timestamp automático.

### 2. Dashboard (`app.py`)
Visualizo los datos con un dashboard interactivo hecho en **Streamlit** donde puedo:
- Ver 4 KPIs principales (registros, usuarios activos promedio/máximo, usuarios comprometidos)
- Dos gráficos interactivos con tendencias por fecha
- Tabla filtrable con opciones para filtrar por rango de fechas, usuarios mínimos, y columnas
- Descargar datos filtrados como CSV con nombre inteligente (incluye el mes)
- Guardar snapshots en historial para auditoría

## Con qué lo construí

```
Backend:
  • Python 3.13
  • Requests (consumir API)
  • Pandas (procesar datos)
  • python-dotenv (variables de entorno seguras)

Frontend:
  • Streamlit 1.30+ (interfaz web interactiva)
  • Plotly 5.18+ (gráficos interactivos)

Testing & Ciclo de vida:
  • Pytest (tests unitarios)
  • Git (versionado)
  • Docker (opcional, para deployment)
```

## Instalación y uso

### 1. Configurar entorno

```powershell
# Crear variable de entorno con tu token de GitHub
[System.Environment]::SetEnvironmentVariable("GITHUB_TOKEN", "ghp_xxxxx", "User")
[System.Environment]::SetEnvironmentVariable("GITHUB_ORG", "tu_organizacion", "User")

# Cerrar y abrir terminal nueva
```

O editar `.env` directamente:
```
GITHUB_TOKEN=tu_token
GITHUB_ORG=tu_organizacion
```

### 2. Instalar dependencias

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 3. Ejecutar

**Recopilar métricas:**
```powershell
.\run_metrics.bat
```

**Ver dashboard:**
```powershell
.\run_dashboard.bat
```

Luego abre `http://localhost:8501` en tu navegador.

## Características principales

✅ **Recopilación automática** - Script que corre cuando quieras  
✅ **Dashboard interactivo** - Filtra, grafica y descargas datos en segundos  
✅ **Nombres inteligentes** - Los CSVs se descargan como `copilot_metrics_2026-02_February.csv`  
✅ **Historial automático** - Guarda snapshots en `history/YYYY-MM/` para auditoría  
✅ **Seguro** - Token guardado en `.env`, nunca en el código  
✅ **Modular** - Fácil de extender (agregar métricas, cambiar visualización, etc.)  

## Estructura del código

```
├── copilot_metrics.py      # Script de recopilación (conexión API + CSV)
├── app.py                  # Dashboard (Streamlit + Plotly)
├── utils.py                # Funciones auxiliares (DataLoader, MetricsProcessor)
├── manage_history.py       # Gestión de archivos históricos
├── data/                   # Almacenamiento de CSVs
│   └── copilot_metrics.csv # Datos actuales (68 registros)
├── history/                # Snapshots organizados por mes
│   └── 2026-02/
│       └── copilot_metrics_2026-02-16_104200.csv
├── test_copilot_metrics.py # Tests (18/18 pasando ✅)
├── requirements.txt        # Dependencias
└── README.md              # Este archivo
```

## Sobre los datos

- **Ubicación:** `data/copilot_metrics.csv`
- **Registros:** 68 (desde 2025-11-08 hasta hoy)
- **Actualización:** Manual cada vez que ejecuto `run_metrics.bat`
- **Columnas:** date, copilot_ide_chat, total_active_users, copilot_dotcom_chat, total_engaged_users, copilot_dotcom_pull_requests, copilot_ide_code_completions, fecha_consulta

## Cosas clave que aprendí

1. **La API de GitHub es simple** - Bearer token + GET request a `/orgs/{org}/copilot/metrics`
2. **Streamlit es potente** - Hice un dashboard profesional en ~400 líneas
3. **Los nombres importan** - `copilot_metrics_2026-02_February.csv` es mejor que `copilot_metrics_20260216_104245.csv`
4. **El historial es útil** - Poder ver qué descargaste y cuándo es crucial para auditoría
5. **Menos es más** - 4 KPIs bien elegidos son mejor que 5 confusos

## Mejoras futuras posibles

- [ ] Integración con GitHub Actions para ejecutar automáticamente cada día
- [ ] Base de datos en lugar de CSV (escalabilidad)
- [ ] Alertas si el uso baja mucho
- [ ] Comparativa con otras organizaciones
- [ ] Exportar a Excel con formato bonito

## ¿Preguntas?

- **Token expirado:** Regenera en https://github.com/settings/tokens
- **API rechaza conexión:** Verifica que `GITHUB_TOKEN` y `GITHUB_ORG` estén correctos
- **Dashboard lento:** Los datos están en CSV; con >10k registros, mejor pasar a DB
- **Agregar métrica nueva:** Edita el CSV o modifica `MetricsProcessor` en `utils.py`

---

**Estado:** ✅ Funcional y en uso  
**Última actualización:** 16 de febrero de 2026  
**Versión:** 2.0 (con historial y descarga inteligente)

---

👨‍💻 **Hecho por:** Santiago David Castro Medina  
**Aprendiz:** SENA  
**Año:** 2026
