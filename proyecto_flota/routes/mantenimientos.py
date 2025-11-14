"""
Rutas API para gestión de mantenimientos
"""

from flask import Blueprint, request, jsonify
from models import Vehiculo, Mantenimiento, Alerta
import csv
import io
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

mantenimientos_bp = Blueprint('mantenimientos', __name__, url_prefix='/api/mantenimientos')

@mantenimientos_bp.route('', methods=['GET'])
def listar_mantenimientos():
    """GET /api/mantenimientos - Listar todos los mantenimientos"""
    try:
        mantenimientos = Mantenimiento.get_all()
        return jsonify({
            'success': True,
            'data': mantenimientos,
            'total': len(mantenimientos)
        })
    except Exception as e:
        logger.error(f"Error al listar mantenimientos: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@mantenimientos_bp.route('/<int:vehiculo_id>', methods=['GET'])
def obtener_mantenimientos_vehiculo(vehiculo_id):
    """GET /api/mantenimientos/<vehiculo_id> - Obtener mantenimientos de un vehículo"""
    try:
        # Verificar que el vehículo existe
        vehiculo = Vehiculo.get_by_id(vehiculo_id)
        if not vehiculo:
            return jsonify({'success': False, 'error': 'Vehículo no encontrado'}), 404

        mantenimientos = Mantenimiento.get_by_vehiculo(vehiculo_id)

        # Calcular coste total
        coste_total = Mantenimiento.get_coste_total(vehiculo_id)

        return jsonify({
            'success': True,
            'data': mantenimientos,
            'total': len(mantenimientos),
            'coste_total': coste_total,
            'vehiculo': vehiculo
        })

    except Exception as e:
        logger.error(f"Error al obtener mantenimientos: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@mantenimientos_bp.route('/proximos', methods=['GET'])
def obtener_proximos_mantenimientos():
    """GET /api/mantenimientos/proximos - Obtener próximos mantenimientos programados"""
    try:
        # Límite de km (por defecto 1000 km)
        limite_km = request.args.get('limite_km', 1000, type=int)

        proximos = Mantenimiento.get_proximos(limite_km)

        # Crear alertas para mantenimientos próximos si no existen
        for m in proximos:
            if m['km_restantes'] < 500:
                # Verificar si ya existe una alerta similar
                alertas_existentes = Alerta.get_by_vehiculo(m['vehiculo_id'], solo_activas=True)
                existe_alerta = any(
                    'mantenimiento' in a['tipo'].lower() and not a['resuelta']
                    for a in alertas_existentes
                )

                if not existe_alerta:
                    Alerta.create(
                        m['vehiculo_id'],
                        'mantenimiento',
                        'info',
                        f'Mantenimiento próximo en {m["km_restantes"]:.0f} km'
                    )

        return jsonify({
            'success': True,
            'data': proximos,
            'total': len(proximos)
        })

    except Exception as e:
        logger.error(f"Error al obtener próximos mantenimientos: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@mantenimientos_bp.route('', methods=['POST'])
def crear_mantenimiento():
    """POST /api/mantenimientos - Crear mantenimiento manual"""
    try:
        data = request.get_json()

        # Validar campos requeridos
        campos_requeridos = ['vehiculo_id', 'tipo', 'descripcion', 'km_realizacion']
        for campo in campos_requeridos:
            if campo not in data:
                return jsonify({
                    'success': False,
                    'error': f'Campo requerido: {campo}'
                }), 400

        # Validar que el vehículo existe
        vehiculo = Vehiculo.get_by_id(data['vehiculo_id'])
        if not vehiculo:
            return jsonify({'success': False, 'error': 'Vehículo no encontrado'}), 404

        # Validar tipo
        tipos_validos = ['preventivo', 'correctivo', 'revision']
        if data['tipo'] not in tipos_validos:
            return jsonify({
                'success': False,
                'error': f'Tipo inválido. Debe ser uno de: {", ".join(tipos_validos)}'
            }), 400

        # Crear mantenimiento
        mantenimiento_id = Mantenimiento.create(data)

        return jsonify({
            'success': True,
            'message': 'Mantenimiento creado correctamente',
            'id': mantenimiento_id
        }), 201

    except Exception as e:
        logger.error(f"Error al crear mantenimiento: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@mantenimientos_bp.route('/import', methods=['POST'])
def importar_csv():
    """POST /api/mantenimientos/import - Importar mantenimientos desde CSV"""
    try:
        # Verificar que se envió un archivo
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'No se envió archivo'}), 400

        file = request.files['file']

        if file.filename == '':
            return jsonify({'success': False, 'error': 'Nombre de archivo vacío'}), 400

        if not file.filename.endswith('.csv'):
            return jsonify({'success': False, 'error': 'El archivo debe ser CSV'}), 400

        # Leer el archivo CSV
        stream = io.StringIO(file.stream.read().decode("UTF8"), newline=None)
        csv_reader = csv.DictReader(stream)

        registros_insertados = 0
        errores = []

        for i, row in enumerate(csv_reader, start=1):
            try:
                # Obtener matrícula del vehículo
                matricula = row.get('matricula') or row.get('vehiculo_matricula')
                if not matricula:
                    errores.append(f"Línea {i}: falta matrícula del vehículo")
                    continue

                # Buscar vehículo por matrícula
                vehiculo = Vehiculo.get_by_matricula(matricula)
                if not vehiculo:
                    errores.append(f"Línea {i}: vehículo {matricula} no encontrado")
                    continue

                # Validar campos requeridos
                if not row.get('tipo') or not row.get('descripcion'):
                    errores.append(f"Línea {i}: faltan campos requeridos")
                    continue

                # Preparar datos
                mantenimiento_data = {
                    'vehiculo_id': vehiculo['id'],
                    'fecha': row.get('fecha', datetime.now().isoformat()),
                    'tipo': row['tipo'].lower(),
                    'descripcion': row['descripcion'],
                    'km_realizacion': float(row.get('km', 0) or row.get('km_realizacion', 0)),
                    'coste': float(row.get('coste', 0) or 0),
                    'taller': row.get('taller', ''),
                    'proximo_mantenimiento_km': float(row['proximo_mantenimiento_km']) if row.get('proximo_mantenimiento_km') else None,
                    'notas': row.get('notas', '')
                }

                # Validar tipo
                if mantenimiento_data['tipo'] not in ['preventivo', 'correctivo', 'revision']:
                    errores.append(f"Línea {i}: tipo inválido '{mantenimiento_data['tipo']}'")
                    continue

                # Crear mantenimiento
                Mantenimiento.create(mantenimiento_data)
                registros_insertados += 1

            except Exception as e:
                errores.append(f"Línea {i}: {str(e)}")

        return jsonify({
            'success': True,
            'message': f'Importación completada: {registros_insertados} registros insertados',
            'registros_insertados': registros_insertados,
            'errores': errores[:50]  # Limitar a 50 errores
        })

    except Exception as e:
        logger.error(f"Error al importar CSV: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500
