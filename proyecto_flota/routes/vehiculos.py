"""
Rutas API para gestión de vehículos
"""

from flask import Blueprint, request, jsonify
from models import Vehiculo
from gemini_service import gemini_service
import logging

logger = logging.getLogger(__name__)

vehiculos_bp = Blueprint('vehiculos', __name__, url_prefix='/api/vehiculos')

@vehiculos_bp.route('', methods=['GET'])
def listar_vehiculos():
    """GET /api/vehiculos - Listar todos los vehículos"""
    try:
        vehiculos = Vehiculo.get_all()
        return jsonify({
            'success': True,
            'data': vehiculos,
            'total': len(vehiculos)
        })
    except Exception as e:
        logger.error(f"Error al listar vehículos: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@vehiculos_bp.route('/<int:vehiculo_id>', methods=['GET'])
def obtener_vehiculo(vehiculo_id):
    """GET /api/vehiculos/<id> - Obtener detalle de un vehículo"""
    try:
        vehiculo = Vehiculo.get_by_id(vehiculo_id)
        if not vehiculo:
            return jsonify({'success': False, 'error': 'Vehículo no encontrado'}), 404

        return jsonify({
            'success': True,
            'data': vehiculo
        })
    except Exception as e:
        logger.error(f"Error al obtener vehículo {vehiculo_id}: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@vehiculos_bp.route('', methods=['POST'])
def crear_vehiculo():
    """POST /api/vehiculos - Crear nuevo vehículo"""
    try:
        data = request.get_json()

        # Validar campos requeridos
        campos_requeridos = ['matricula', 'marca', 'modelo', 'año', 'tipo_motor']
        for campo in campos_requeridos:
            if campo not in data:
                return jsonify({
                    'success': False,
                    'error': f'Campo requerido: {campo}'
                }), 400

        # Validar tipo de motor
        tipos_validos = ['electrico', 'hibrido', 'gasolina', 'diesel', 'industrial']
        if data['tipo_motor'] not in tipos_validos:
            return jsonify({
                'success': False,
                'error': f'Tipo de motor inválido. Debe ser uno de: {", ".join(tipos_validos)}'
            }), 400

        # Verificar que la matrícula no exista
        existente = Vehiculo.get_by_matricula(data['matricula'])
        if existente:
            return jsonify({
                'success': False,
                'error': 'Ya existe un vehículo con esa matrícula'
            }), 400

        # Crear vehículo
        vehiculo_id = Vehiculo.create(data)

        return jsonify({
            'success': True,
            'message': 'Vehículo creado correctamente',
            'id': vehiculo_id
        }), 201

    except Exception as e:
        logger.error(f"Error al crear vehículo: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@vehiculos_bp.route('/<int:vehiculo_id>', methods=['PUT'])
def actualizar_vehiculo(vehiculo_id):
    """PUT /api/vehiculos/<id> - Actualizar vehículo"""
    try:
        # Verificar que existe
        vehiculo = Vehiculo.get_by_id(vehiculo_id)
        if not vehiculo:
            return jsonify({'success': False, 'error': 'Vehículo no encontrado'}), 404

        data = request.get_json()

        # Validar tipo de motor si se envía
        if 'tipo_motor' in data:
            tipos_validos = ['electrico', 'hibrido', 'gasolina', 'diesel', 'industrial']
            if data['tipo_motor'] not in tipos_validos:
                return jsonify({
                    'success': False,
                    'error': f'Tipo de motor inválido. Debe ser uno de: {", ".join(tipos_validos)}'
                }), 400

        # Validar estado si se envía
        if 'estado' in data:
            estados_validos = ['activo', 'taller', 'inactivo']
            if data['estado'] not in estados_validos:
                return jsonify({
                    'success': False,
                    'error': f'Estado inválido. Debe ser uno de: {", ".join(estados_validos)}'
                }), 400

        # Actualizar vehículo
        Vehiculo.update(vehiculo_id, data)

        return jsonify({
            'success': True,
            'message': 'Vehículo actualizado correctamente'
        })

    except Exception as e:
        logger.error(f"Error al actualizar vehículo {vehiculo_id}: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@vehiculos_bp.route('/<int:vehiculo_id>', methods=['DELETE'])
def eliminar_vehiculo(vehiculo_id):
    """DELETE /api/vehiculos/<id> - Eliminar vehículo"""
    try:
        # Verificar que existe
        vehiculo = Vehiculo.get_by_id(vehiculo_id)
        if not vehiculo:
            return jsonify({'success': False, 'error': 'Vehículo no encontrado'}), 404

        # Eliminar vehículo (también elimina telemetría, mantenimientos y alertas por CASCADE)
        Vehiculo.delete(vehiculo_id)

        return jsonify({
            'success': True,
            'message': 'Vehículo eliminado correctamente'
        })

    except Exception as e:
        logger.error(f"Error al eliminar vehículo {vehiculo_id}: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@vehiculos_bp.route('/stats', methods=['GET'])
def estadisticas_flota():
    """GET /api/vehiculos/stats - Obtener estadísticas de la flota"""
    try:
        stats = Vehiculo.get_stats()
        return jsonify({
            'success': True,
            'data': stats
        })
    except Exception as e:
        logger.error(f"Error al obtener estadísticas: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@vehiculos_bp.route('/<int:vehiculo_id>/analizar', methods=['POST'])
def analizar_vehiculo_ia(vehiculo_id):
    """POST /api/vehiculos/<id>/analizar - Análisis con IA"""
    try:
        # Verificar que el vehículo existe
        vehiculo = Vehiculo.get_by_id(vehiculo_id)
        if not vehiculo:
            return jsonify({'success': False, 'error': 'Vehículo no encontrado'}), 404

        # Realizar análisis con Gemini
        resultado = gemini_service.analizar_vehiculo(vehiculo_id)

        if resultado.get('error'):
            return jsonify({
                'success': False,
                'error': resultado.get('mensaje', 'Error desconocido')
            }), 500

        return jsonify({
            'success': True,
            'data': resultado
        })

    except Exception as e:
        logger.error(f"Error al analizar vehículo {vehiculo_id}: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500
