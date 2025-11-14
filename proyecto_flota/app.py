#!/usr/bin/env python3
"""
Aplicación Flask - Sistema de Gestión de Flota de Vehículos
"""

from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
import os
import logging
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

# Importar blueprints
from routes.vehiculos import vehiculos_bp
from routes.telemetria import telemetria_bp
from routes.mantenimientos import mantenimientos_bp
from routes.alertas import alertas_bp

# Importar modelos para dashboard
from models import Vehiculo, Alerta, Mantenimiento

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Crear aplicación Flask
app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16 MB max file size

# Habilitar CORS
CORS(app)

# Registrar blueprints de API
app.register_blueprint(vehiculos_bp)
app.register_blueprint(telemetria_bp)
app.register_blueprint(mantenimientos_bp)
app.register_blueprint(alertas_bp)

# ==================== RUTAS DE PÁGINAS HTML ====================

@app.route('/')
def index():
    """Página principal - Dashboard"""
    return render_template('dashboard.html')

@app.route('/vehiculos')
def vehiculos():
    """Página de gestión de vehículos"""
    return render_template('vehiculos.html')

@app.route('/vehiculo/<int:vehiculo_id>')
def vehiculo_detalle(vehiculo_id):
    """Página de detalle de un vehículo"""
    return render_template('vehiculo_detalle.html', vehiculo_id=vehiculo_id)

@app.route('/telemetria')
def telemetria():
    """Página de visualización de telemetría"""
    return render_template('telemetria.html')

@app.route('/mantenimientos')
def mantenimientos():
    """Página de gestión de mantenimientos"""
    return render_template('mantenimientos.html')

@app.route('/alertas')
def alertas():
    """Página de gestión de alertas"""
    return render_template('alertas.html')

@app.route('/importar')
def importar():
    """Página de importación de datos"""
    return render_template('importar.html')

@app.route('/configuracion')
def configuracion():
    """Página de configuración"""
    return render_template('configuracion.html')

# ==================== API PARA DASHBOARD ====================

@app.route('/api/dashboard/stats')
def dashboard_stats():
    """Obtener estadísticas para el dashboard"""
    try:
        # Estadísticas de vehículos
        stats_vehiculos = Vehiculo.get_stats()

        # Alertas activas
        alertas_activas = Alerta.get_all(solo_activas=True)
        count_alertas = Alerta.get_count_by_severidad()

        # Próximos mantenimientos
        proximos_mantenimientos = Mantenimiento.get_proximos(limite_km=1000)

        return jsonify({
            'success': True,
            'data': {
                'vehiculos': stats_vehiculos,
                'alertas': {
                    'total': len(alertas_activas),
                    'por_severidad': count_alertas,
                    'lista': alertas_activas[:5]  # Top 5 alertas
                },
                'mantenimientos': {
                    'proximos': proximos_mantenimientos[:5]  # Top 5 próximos
                }
            }
        })
    except Exception as e:
        logger.error(f"Error al obtener estadísticas del dashboard: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

# ==================== MANEJO DE ERRORES ====================

@app.errorhandler(404)
def not_found(error):
    """Manejo de error 404"""
    if request.path.startswith('/api/'):
        return jsonify({'success': False, 'error': 'Endpoint no encontrado'}), 404
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    """Manejo de error 500"""
    logger.error(f"Error interno del servidor: {error}")
    if request.path.startswith('/api/'):
        return jsonify({'success': False, 'error': 'Error interno del servidor'}), 500
    return render_template('500.html'), 500

@app.errorhandler(413)
def request_entity_too_large(error):
    """Manejo de error 413 - Archivo demasiado grande"""
    return jsonify({'success': False, 'error': 'Archivo demasiado grande (máximo 16 MB)'}), 413

# ==================== INFORMACIÓN DE LA APLICACIÓN ====================

@app.route('/api/info')
def app_info():
    """Información de la aplicación"""
    return jsonify({
        'app': 'Sistema de Gestión de Flota',
        'version': '1.0.0',
        'description': 'Sistema profesional de gestión de flota de vehículos con análisis predictivo mediante IA',
        'endpoints': {
            'vehiculos': '/api/vehiculos',
            'telemetria': '/api/telemetria',
            'mantenimientos': '/api/mantenimientos',
            'alertas': '/api/alertas'
        }
    })

# ==================== FUNCIÓN PRINCIPAL ====================

if __name__ == '__main__':
    # Verificar que existe la base de datos
    if not os.path.exists('flota.db'):
        logger.warning("Base de datos no encontrada. Ejecuta 'python init_db.py' primero.")
        print("\n" + "="*60)
        print("  ⚠️  BASE DE DATOS NO ENCONTRADA")
        print("="*60)
        print("\nPor favor, ejecuta primero:")
        print("  python init_db.py\n")
        print("="*60 + "\n")
    else:
        logger.info("Iniciando servidor Flask...")
        print("\n" + "="*60)
        print("  🚗 SISTEMA DE GESTIÓN DE FLOTA")
        print("="*60)
        print("\n✅ Servidor iniciado correctamente")
        print(f"\n🌐 Accede a la aplicación en:")
        print(f"   http://localhost:5000")
        print("\n" + "="*60 + "\n")

        # Iniciar servidor
        app.run(
            host='0.0.0.0',
            port=int(os.getenv('PORT', 5000)),
            debug=os.getenv('DEBUG', 'True').lower() == 'true'
        )
