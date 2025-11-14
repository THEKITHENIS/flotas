"""
Rutas API para gestión de alertas
"""

from flask import Blueprint, request, jsonify
from models import Vehiculo, Alerta
import logging

logger = logging.getLogger(__name__)

alertas_bp = Blueprint('alertas', __name__, url_prefix='/api/alertas')

@alertas_bp.route('', methods=['GET'])
def listar_alertas():
    """GET /api/alertas - Listar todas las alertas"""
    try:
        # Parámetro para filtrar solo activas
        solo_activas = request.args.get('activas', 'false').lower() == 'true'

        alertas = Alerta.get_all(solo_activas=solo_activas)

        # Contar por severidad
        count_severidad = Alerta.get_count_by_severidad()

        return jsonify({
            'success': True,
            'data': alertas,
            'total': len(alertas),
            'count_by_severidad': count_severidad
        })

    except Exception as e:
        logger.error(f"Error al listar alertas: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@alertas_bp.route('/<int:vehiculo_id>', methods=['GET'])
def obtener_alertas_vehiculo(vehiculo_id):
    """GET /api/alertas/<vehiculo_id> - Obtener alertas de un vehículo"""
    try:
        # Verificar que el vehículo existe
        vehiculo = Vehiculo.get_by_id(vehiculo_id)
        if not vehiculo:
            return jsonify({'success': False, 'error': 'Vehículo no encontrado'}), 404

        # Parámetro para filtrar solo activas
        solo_activas = request.args.get('activas', 'false').lower() == 'true'

        alertas = Alerta.get_by_vehiculo(vehiculo_id, solo_activas=solo_activas)

        return jsonify({
            'success': True,
            'data': alertas,
            'total': len(alertas),
            'vehiculo': vehiculo
        })

    except Exception as e:
        logger.error(f"Error al obtener alertas del vehículo: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@alertas_bp.route('/<int:alerta_id>/resolver', methods=['PUT'])
def resolver_alerta(alerta_id):
    """PUT /api/alertas/<id>/resolver - Marcar alerta como resuelta"""
    try:
        # Aquí podrías verificar que la alerta existe primero
        # pero el modelo ya maneja el caso de ID inexistente

        Alerta.resolver(alerta_id)

        return jsonify({
            'success': True,
            'message': 'Alerta marcada como resuelta'
        })

    except Exception as e:
        logger.error(f"Error al resolver alerta {alerta_id}: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@alertas_bp.route('/stats', methods=['GET'])
def estadisticas_alertas():
    """GET /api/alertas/stats - Obtener estadísticas de alertas"""
    try:
        # Contar alertas activas por severidad
        count_severidad = Alerta.get_count_by_severidad()

        # Total de alertas activas
        total_activas = sum(count_severidad.values())

        return jsonify({
            'success': True,
            'data': {
                'total_activas': total_activas,
                'por_severidad': count_severidad
            }
        })

    except Exception as e:
        logger.error(f"Error al obtener estadísticas de alertas: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500
