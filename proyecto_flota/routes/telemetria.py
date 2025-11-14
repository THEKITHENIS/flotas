"""
Rutas API para gestión de telemetría
"""

from flask import Blueprint, request, jsonify
from models import Vehiculo, Telemetria, Alerta
from werkzeug.utils import secure_filename
import csv
import io
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

telemetria_bp = Blueprint('telemetria', __name__, url_prefix='/api/telemetria')

@telemetria_bp.route('/<int:vehiculo_id>', methods=['GET'])
def obtener_telemetria(vehiculo_id):
    """GET /api/telemetria/<vehiculo_id> - Obtener historial de telemetría"""
    try:
        # Verificar que el vehículo existe
        vehiculo = Vehiculo.get_by_id(vehiculo_id)
        if not vehiculo:
            return jsonify({'success': False, 'error': 'Vehículo no encontrado'}), 404

        # Parámetros de paginación
        limit = request.args.get('limit', 100, type=int)
        offset = request.args.get('offset', 0, type=int)

        # Filtros de fecha
        fecha_inicio = request.args.get('fecha_inicio')
        fecha_fin = request.args.get('fecha_fin')

        # Obtener telemetría
        datos = Telemetria.get_by_vehiculo(
            vehiculo_id,
            limit=limit,
            offset=offset,
            fecha_inicio=fecha_inicio,
            fecha_fin=fecha_fin
        )

        return jsonify({
            'success': True,
            'data': datos,
            'total': len(datos),
            'vehiculo': vehiculo
        })

    except Exception as e:
        logger.error(f"Error al obtener telemetría: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@telemetria_bp.route('/<int:vehiculo_id>/stats', methods=['GET'])
def obtener_estadisticas(vehiculo_id):
    """GET /api/telemetria/<vehiculo_id>/stats - Estadísticas de telemetría"""
    try:
        # Verificar que el vehículo existe
        vehiculo = Vehiculo.get_by_id(vehiculo_id)
        if not vehiculo:
            return jsonify({'success': False, 'error': 'Vehículo no encontrado'}), 404

        # Filtros de fecha
        fecha_inicio = request.args.get('fecha_inicio')
        fecha_fin = request.args.get('fecha_fin')

        # Obtener estadísticas
        stats = Telemetria.get_stats(vehiculo_id, fecha_inicio, fecha_fin)

        return jsonify({
            'success': True,
            'data': stats,
            'vehiculo': vehiculo
        })

    except Exception as e:
        logger.error(f"Error al obtener estadísticas: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@telemetria_bp.route('/import', methods=['POST'])
def importar_csv():
    """POST /api/telemetria/import - Importar telemetría desde CSV"""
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
                matricula = row.get('vehiculo_matricula') or row.get('matricula')
                if not matricula:
                    errores.append(f"Línea {i}: falta matrícula del vehículo")
                    continue

                # Buscar vehículo por matrícula
                vehiculo = Vehiculo.get_by_matricula(matricula)
                if not vehiculo:
                    errores.append(f"Línea {i}: vehículo {matricula} no encontrado")
                    continue

                # Preparar datos de telemetría
                telemetria_data = {
                    'vehiculo_id': vehiculo['id'],
                    'timestamp': row.get('timestamp', datetime.now().isoformat())
                }

                # Mapear todas las columnas del CSV a la telemetría
                # Solo incluir columnas que existen en la tabla
                for key, value in row.items():
                    if key in ['vehiculo_matricula', 'matricula']:
                        continue

                    # Limpiar el nombre de la columna
                    key_clean = key.strip().lower()

                    # Si la columna existe en el modelo y tiene valor
                    if key_clean in Telemetria.COLUMNAS and value and value.strip():
                        try:
                            # Intentar convertir a número si es posible
                            if key_clean in ['timestamp', 'dtc_codes', 'modo_hibrido', 'cargador_estado', 'airbag_estado', 'datos_json']:
                                telemetria_data[key_clean] = value
                            elif key_clean in ['abs_activo', 'esp_activo', 'control_traccion_activo', 'mil_estado', 'pto_activo']:
                                telemetria_data[key_clean] = value.lower() in ['true', '1', 'yes', 'si']
                            elif key_clean in ['dpf_regeneraciones_totales', 'bateria_ev_ciclos_carga', 'numero_dtcs', 'marcha_actual', 'tiempo_funcionamiento']:
                                telemetria_data[key_clean] = int(float(value))
                            else:
                                telemetria_data[key_clean] = float(value)
                        except ValueError:
                            # Si no se puede convertir, guardar como texto
                            telemetria_data[key_clean] = value

                # Insertar registro
                Telemetria.create(telemetria_data)
                registros_insertados += 1

                # Verificar alertas en tiempo real
                _verificar_alertas(vehiculo['id'], telemetria_data)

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

def _verificar_alertas(vehiculo_id, datos):
    """Verificar y crear alertas basadas en datos de telemetría"""
    try:
        # Temperatura motor alta
        if datos.get('temperatura_motor'):
            temp = datos['temperatura_motor']
            if temp > 110:
                Alerta.create(
                    vehiculo_id,
                    'temperatura',
                    'critical',
                    f'Temperatura del motor crítica: {temp:.1f}°C'
                )
            elif temp > 100:
                Alerta.create(
                    vehiculo_id,
                    'temperatura',
                    'warning',
                    f'Temperatura del motor alta: {temp:.1f}°C'
                )

        # Presión de aceite baja
        if datos.get('presion_aceite'):
            presion = datos['presion_aceite']
            if presion < 20:
                Alerta.create(
                    vehiculo_id,
                    'presion',
                    'critical',
                    f'Presión de aceite crítica: {presion:.1f} PSI'
                )

        # Batería eléctrica baja
        if datos.get('bateria_ev_soc'):
            soc = datos['bateria_ev_soc']
            if soc < 10:
                Alerta.create(
                    vehiculo_id,
                    'bateria',
                    'warning',
                    f'Batería muy baja: {soc:.0f}%'
                )

        # AdBlue bajo (diesel)
        if datos.get('scr_nivel_adblue'):
            adblue = datos['scr_nivel_adblue']
            if adblue < 10:
                Alerta.create(
                    vehiculo_id,
                    'otros',
                    'warning',
                    f'Nivel AdBlue bajo: {adblue:.0f}%'
                )

        # DPF saturado (diesel)
        if datos.get('dpf_nivel_hollin'):
            hollin = datos['dpf_nivel_hollin']
            if hollin > 80:
                Alerta.create(
                    vehiculo_id,
                    'otros',
                    'warning',
                    f'Filtro de partículas saturado: {hollin:.0f}%'
                )

        # Códigos DTC detectados
        if datos.get('dtc_codes') and datos['dtc_codes'].strip():
            Alerta.create(
                vehiculo_id,
                'dtc',
                'warning',
                f'Códigos de error detectados: {datos["dtc_codes"]}'
            )

        # Presión neumáticos baja
        for neumatico in ['df', 'di', 'tf', 'ti']:
            key = f'presion_neumatico_{neumatico}'
            if datos.get(key):
                presion = datos[key]
                if presion < 1.8:  # bar
                    Alerta.create(
                        vehiculo_id,
                        'presion',
                        'info',
                        f'Presión neumático {neumatico.upper()} baja: {presion:.1f} bar'
                    )

    except Exception as e:
        logger.error(f"Error al verificar alertas: {e}")
