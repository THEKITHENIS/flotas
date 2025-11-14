# Sistema de Gestión de Flota de Vehículos

Sistema profesional de gestión de flotas con análisis predictivo mediante IA (Google Gemini).

## Características Principales

- **Gestión de Vehículos**: CRUD completo con soporte para vehículos eléctricos, híbridos, gasolina, diesel e industriales
- **Telemetría Avanzada**: Más de 100 PIDs (Parameter IDs) para diferentes tipos de vehículos
- **Sistema de Alertas**: Monitorización automática con alertas en tiempo real
- **Mantenimientos**: Registro completo de mantenimientos y programación
- **Análisis IA**: Diagnóstico predictivo y recomendaciones con Google Gemini
- **Importación CSV**: Carga masiva de telemetría y mantenimientos
- **Visualización**: Gráficos interactivos con Chart.js y mapas con Leaflet.js
- **Dashboard**: Panel de control con estadísticas en tiempo real

## Tecnologías Utilizadas

### Backend
- **Python 3.8+**
- **Flask**: Framework web
- **SQLite**: Base de datos
- **Google Gemini API**: Análisis predictivo con IA

### Frontend
- **HTML5, CSS3, JavaScript**
- **Chart.js**: Gráficos interactivos
- **Leaflet.js**: Mapas GPS
- **DataTables.js**: Tablas avanzadas
- **Font Awesome**: Iconos

## Requisitos Previos

- Python 3.8 o superior
- pip (gestor de paquetes de Python)
- Navegador web moderno
- (Opcional) API Key de Google Gemini para análisis IA

## Instalación

### 1. Clonar o descargar el proyecto

```bash
cd proyecto_flota
```

### 2. Crear entorno virtual (recomendado)

```bash
python -m venv venv

# En Windows:
venv\Scripts\activate

# En Linux/Mac:
source venv/bin/activate
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Configurar variables de entorno

Crea un archivo `.env` en la raíz del proyecto:

```env
# Flask
SECRET_KEY=tu-clave-secreta-aqui
DEBUG=True
PORT=5000

# Google Gemini API (opcional)
GEMINI_API_KEY=tu-api-key-de-gemini
```

Para obtener una API Key de Gemini:
1. Visita https://makersuite.google.com/app/apikey
2. Inicia sesión con tu cuenta de Google
3. Crea una nueva API Key
4. Cópiala en el archivo `.env`

### 5. Inicializar la base de datos

```bash
python init_db.py
```

Opciones:
- Ejecutar sin argumentos: preguntará si deseas crear datos de ejemplo
- Con datos de ejemplo: `python init_db.py --con-datos`

### 6. Iniciar el servidor

```bash
python app.py
```

La aplicación estará disponible en: http://localhost:5000

## Estructura del Proyecto

```
proyecto_flota/
├── app.py                  # Servidor Flask principal
├── database.py             # Gestión de base de datos
├── models.py               # Modelos de datos
├── gemini_service.py       # Integración con Gemini IA
├── init_db.py              # Script de inicialización
├── requirements.txt        # Dependencias
├── .env                    # Variables de entorno (crear)
├── flota.db               # Base de datos SQLite (se crea automáticamente)
│
├── routes/                 # Endpoints de la API
│   ├── vehiculos.py
│   ├── telemetria.py
│   ├── mantenimientos.py
│   └── alertas.py
│
├── static/                 # Archivos estáticos
│   ├── css/
│   │   └── styles.css
│   └── js/
│       └── main.js
│
└── templates/              # Plantillas HTML
    ├── base.html
    ├── dashboard.html
    ├── vehiculos.html
    ├── telemetria.html
    ├── mantenimientos.html
    ├── alertas.html
    ├── importar.html
    ├── configuracion.html
    └── vehiculo_detalle.html
```

## Uso de la Aplicación

### 1. Dashboard

El dashboard muestra:
- Total de vehículos por tipo de motor
- Alertas activas por severidad
- Próximos mantenimientos
- Gráficos de la flota

### 2. Gestión de Vehículos

- **Listar**: Ver todos los vehículos con filtros
- **Crear**: Añadir nuevo vehículo
- **Editar**: Modificar información
- **Eliminar**: Borrar vehículo (elimina también su telemetría, mantenimientos y alertas)
- **Ver Detalle**: Información completa del vehículo
- **Análisis IA**: Diagnóstico predictivo con Gemini

### 3. Telemetría

- Seleccionar vehículo
- Filtrar por rango de fechas
- Ver gráficos de:
  - Velocidad
  - Temperatura motor
  - RPM
  - Nivel combustible
- Visualizar rutas GPS en mapa

### 4. Mantenimientos

- Registrar mantenimientos manuales
- Importar desde CSV
- Ver historial completo
- Próximos mantenimientos programados

### 5. Alertas

- Ver alertas activas y resueltas
- Filtrar por severidad (critical, warning, info)
- Marcar como resueltas
- Sistema automático de generación de alertas

### 6. Importar Datos

#### Importar Telemetría (CSV)

Formato del CSV:
```csv
timestamp,vehiculo_matricula,latitud,longitud,rpm,velocidad,temperatura_motor,...
2024-01-15 10:30:00,1234ABC,40.4168,-3.7038,2500,80,90,...
```

Columnas soportadas (más de 100):
- **Básicas**: timestamp, vehiculo_matricula, latitud, longitud
- **Motor**: rpm, velocidad, carga_motor, throtle_position
- **Temperatura**: temperatura_motor, temperatura_aceite, temperatura_turbo
- **Combustible**: nivel_combustible, consumo_instantaneo, presion_combustible
- **Eléctrico**: bateria_ev_soc, autonomia_restante, consumo_electrico
- **Híbrido**: bateria_hibrida_soc, modo_hibrido, energia_regenerada
- **Diesel**: dpf_nivel_hollin, scr_nivel_adblue, egr_posicion
- Y muchos más...

#### Importar Mantenimientos (CSV)

Formato del CSV:
```csv
fecha,matricula,tipo,descripcion,km,coste,taller
2024-01-15,1234ABC,preventivo,Cambio de aceite,15000,120.50,Taller Oficial
```

## API REST

### Vehículos

- `GET /api/vehiculos` - Listar todos
- `GET /api/vehiculos/<id>` - Obtener detalle
- `POST /api/vehiculos` - Crear nuevo
- `PUT /api/vehiculos/<id>` - Actualizar
- `DELETE /api/vehiculos/<id>` - Eliminar
- `GET /api/vehiculos/stats` - Estadísticas
- `POST /api/vehiculos/<id>/analizar` - Análisis IA

### Telemetría

- `GET /api/telemetria/<vehiculo_id>` - Obtener historial
- `GET /api/telemetria/<vehiculo_id>/stats` - Estadísticas
- `POST /api/telemetria/import` - Importar CSV

### Mantenimientos

- `GET /api/mantenimientos` - Listar todos
- `GET /api/mantenimientos/<vehiculo_id>` - Por vehículo
- `GET /api/mantenimientos/proximos` - Próximos programados
- `POST /api/mantenimientos` - Crear nuevo
- `POST /api/mantenimientos/import` - Importar CSV

### Alertas

- `GET /api/alertas` - Listar todas
- `GET /api/alertas/<vehiculo_id>` - Por vehículo
- `PUT /api/alertas/<id>/resolver` - Marcar como resuelta
- `GET /api/alertas/stats` - Estadísticas

### Dashboard

- `GET /api/dashboard/stats` - Estadísticas completas

## Análisis con IA (Gemini)

El análisis con IA proporciona:

1. **Estado General**: Evaluación del vehículo basada en datos de telemetría
2. **Problemas Detectados**: Anomalías y patrones preocupantes
3. **Predicción de Fallos**: Componentes que podrían fallar próximamente
4. **Recomendaciones**: Mantenimientos preventivos sugeridos
5. **Análisis de Uso**: Evaluación del estilo de conducción y eficiencia

Para usar esta funcionalidad:
1. Configura tu GEMINI_API_KEY en el archivo `.env`
2. Haz clic en "Análisis IA" en la página de vehículos
3. Espera el análisis (puede tardar unos segundos)

## Sistema de Alertas Automáticas

El sistema genera alertas automáticamente cuando:

- **Temperatura motor > 110°C**: Alerta crítica
- **Temperatura motor > 100°C**: Advertencia
- **Presión aceite < 20 PSI**: Alerta crítica
- **Batería EV < 10%**: Advertencia
- **AdBlue < 10%**: Advertencia
- **DPF saturado > 80%**: Advertencia
- **Códigos DTC detectados**: Advertencia
- **Presión neumáticos < 1.8 bar**: Información
- **Mantenimiento próximo < 500 km**: Información

## Datos de Ejemplo

Al inicializar la base de datos con `--con-datos`, se crean:

- 6 vehículos de ejemplo (Tesla, Toyota Prius, Mercedes Sprinter, Ford Transit, VW Golf, Caterpillar CAT)
- 20 registros de telemetría por vehículo
- Mantenimientos de ejemplo
- Alertas de ejemplo

## Solución de Problemas

### Error: "Base de datos no encontrada"

```bash
python init_db.py
```

### Error: "ModuleNotFoundError"

```bash
pip install -r requirements.txt
```

### Error: "API Key de Gemini inválida"

Verifica que tu GEMINI_API_KEY en el archivo `.env` sea correcta.
El sistema funcionará sin problemas excepto la funcionalidad de análisis IA.

### Puerto 5000 ya en uso

Cambia el puerto en el archivo `.env`:
```env
PORT=8000
```

O al ejecutar:
```bash
PORT=8000 python app.py
```

## Producción

Para desplegar en producción con Gunicorn:

```bash
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

Recomendaciones adicionales:
- Usar un proxy inverso (nginx)
- Configurar SSL/HTTPS
- Usar una base de datos más robusta (PostgreSQL)
- Implementar autenticación y autorización
- Configurar backups automáticos

## Seguridad

- Cambia el `SECRET_KEY` en producción
- No expongas directamente el servidor Flask
- Implementa autenticación antes de desplegar
- Valida y sanitiza todos los inputs del usuario
- Mantén las dependencias actualizadas

## Licencia

Este proyecto es de código abierto y está disponible bajo la licencia MIT.

## Soporte

Para problemas o preguntas:
- Revisa la documentación
- Verifica los logs de la aplicación
- Comprueba que todas las dependencias estén instaladas

## Versión

**v1.0.0** - Sistema completo de gestión de flota con análisis IA

---

**Desarrollado con Python, Flask y Google Gemini**
