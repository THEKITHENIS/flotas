from datetime import datetime
from database import execute_query, get_db
import json

class Vehiculo:
    """Modelo para vehículos"""

    @staticmethod
    def get_all():
        """Obtener todos los vehículos"""
        rows = execute_query('SELECT * FROM vehiculos ORDER BY fecha_alta DESC')
        return [dict(row) for row in rows]

    @staticmethod
    def get_by_id(vehiculo_id):
        """Obtener vehículo por ID"""
        rows = execute_query('SELECT * FROM vehiculos WHERE id = ?', (vehiculo_id,))
        return dict(rows[0]) if rows else None

    @staticmethod
    def get_by_matricula(matricula):
        """Obtener vehículo por matrícula"""
        rows = execute_query('SELECT * FROM vehiculos WHERE matricula = ?', (matricula,))
        return dict(rows[0]) if rows else None

    @staticmethod
    def create(data):
        """Crear nuevo vehículo"""
        query = '''
            INSERT INTO vehiculos (matricula, marca, modelo, año, tipo_motor, km_actuales, estado)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        '''
        params = (
            data['matricula'],
            data['marca'],
            data['modelo'],
            data['año'],
            data['tipo_motor'],
            data.get('km_actuales', 0),
            data.get('estado', 'activo')
        )
        return execute_query(query, params, fetch=False)

    @staticmethod
    def update(vehiculo_id, data):
        """Actualizar vehículo"""
        query = '''
            UPDATE vehiculos
            SET matricula=?, marca=?, modelo=?, año=?, tipo_motor=?, km_actuales=?, estado=?
            WHERE id=?
        '''
        params = (
            data['matricula'],
            data['marca'],
            data['modelo'],
            data['año'],
            data['tipo_motor'],
            data['km_actuales'],
            data['estado'],
            vehiculo_id
        )
        execute_query(query, params, fetch=False)
        return True

    @staticmethod
    def delete(vehiculo_id):
        """Eliminar vehículo"""
        execute_query('DELETE FROM vehiculos WHERE id = ?', (vehiculo_id,), fetch=False)
        return True

    @staticmethod
    def get_stats():
        """Obtener estadísticas de la flota"""
        stats = {}

        # Total de vehículos
        result = execute_query('SELECT COUNT(*) as total FROM vehiculos')
        stats['total'] = result[0]['total']

        # Vehículos por tipo de motor
        result = execute_query('''
            SELECT tipo_motor, COUNT(*) as count
            FROM vehiculos
            GROUP BY tipo_motor
        ''')
        stats['por_tipo_motor'] = {row['tipo_motor']: row['count'] for row in result}

        # Vehículos por estado
        result = execute_query('''
            SELECT estado, COUNT(*) as count
            FROM vehiculos
            GROUP BY estado
        ''')
        stats['por_estado'] = {row['estado']: row['count'] for row in result}

        return stats


class Telemetria:
    """Modelo para telemetría"""

    # Mapeo de columnas de la tabla telemetría
    COLUMNAS = [
        'vehiculo_id', 'timestamp', 'latitud', 'longitud',
        # PIDs Motor General
        'rpm', 'velocidad', 'carga_motor', 'throtle_position', 'presion_multiple_admision',
        'maf', 'tiempo_funcionamiento',
        # Temperatura
        'temperatura_motor', 'temperatura_aceite', 'temperatura_admision', 'temperatura_catalizador',
        # Combustible
        'nivel_combustible', 'consumo_instantaneo', 'presion_combustible',
        'trim_combustible_corto', 'trim_combustible_largo',
        # Aceite
        'presion_aceite', 'vida_aceite_restante',
        # Turbo
        'presion_turbo', 'temperatura_turbo',
        # Sistema Eléctrico
        'voltaje_bateria', 'corriente_bateria', 'voltaje_alternador',
        # Emisiones Diesel
        'egr_posicion', 'egr_error', 'egr_temperatura', 'dpf_presion_diferencial',
        'dpf_temperatura_entrada', 'dpf_temperatura_salida', 'dpf_nivel_hollin',
        'dpf_distancia_regeneracion', 'dpf_regeneraciones_totales', 'scr_nivel_adblue',
        'scr_temperatura', 'nox_sensor_antes', 'nox_sensor_despues',
        # Emisiones Gasolina
        'o2_sensor_b1s1', 'o2_sensor_b1s2', 'o2_sensor_b2s1', 'o2_sensor_b2s2', 'lambda',
        # Vehículos Híbridos
        'bateria_hibrida_soc', 'bateria_hibrida_voltaje', 'bateria_hibrida_corriente',
        'bateria_hibrida_temperatura', 'bateria_hibrida_salud', 'motor_electrico_rpm',
        'motor_electrico_torque', 'motor_electrico_temperatura', 'modo_hibrido',
        'energia_regenerada', 'inversor_temperatura',
        # Vehículos Eléctricos
        'bateria_ev_soc', 'bateria_ev_voltaje', 'bateria_ev_corriente',
        'bateria_ev_temperatura_min', 'bateria_ev_temperatura_max', 'bateria_ev_temperatura_media',
        'bateria_ev_salud', 'bateria_ev_capacidad_actual', 'bateria_ev_capacidad_total',
        'bateria_ev_ciclos_carga', 'autonomia_restante', 'consumo_electrico',
        'motor_electrico_principal_rpm', 'motor_electrico_principal_temperatura',
        'motor_electrico_principal_potencia', 'motor_electrico_trasero_rpm',
        'motor_electrico_trasero_temperatura', 'cargador_estado', 'cargador_potencia',
        'cargador_voltaje', 'cargador_corriente', 'temperatura_electronica_potencia',
        # Transmisión
        'marcha_actual', 'temperatura_transmision', 'presion_transmision',
        # Frenos
        'presion_freno', 'desgaste_pastillas_delanteras', 'desgaste_pastillas_traseras',
        'temperatura_frenos_delanteros', 'temperatura_frenos_traseros',
        # Neumáticos
        'presion_neumatico_df', 'presion_neumatico_di', 'presion_neumatico_tf', 'presion_neumatico_ti',
        'temperatura_neumatico_df', 'temperatura_neumatico_di', 'temperatura_neumatico_tf', 'temperatura_neumatico_ti',
        # Sistemas Avanzados
        'abs_activo', 'esp_activo', 'control_traccion_activo', 'airbag_estado',
        # Diagnóstico
        'dtc_codes', 'mil_estado', 'numero_dtcs',
        # Maquinaria Industrial
        'horas_motor', 'presion_hidraulica', 'temperatura_hidraulica', 'nivel_hidraulico',
        'pto_rpm', 'pto_activo',
        # Otros
        'odometro', 'distancia_viaje', 'altitud', 'pendiente',
        'aceleracion_x', 'aceleracion_y', 'aceleracion_z',
        # Flexibilidad
        'datos_json'
    ]

    @staticmethod
    def get_by_vehiculo(vehiculo_id, limit=100, offset=0, fecha_inicio=None, fecha_fin=None):
        """Obtener telemetría de un vehículo"""
        query = 'SELECT * FROM telemetria WHERE vehiculo_id = ?'
        params = [vehiculo_id]

        if fecha_inicio:
            query += ' AND timestamp >= ?'
            params.append(fecha_inicio)
        if fecha_fin:
            query += ' AND timestamp <= ?'
            params.append(fecha_fin)

        query += ' ORDER BY timestamp DESC LIMIT ? OFFSET ?'
        params.extend([limit, offset])

        rows = execute_query(query, tuple(params))
        return [dict(row) for row in rows]

    @staticmethod
    def get_latest(vehiculo_id, limit=1):
        """Obtener últimos registros de telemetría"""
        rows = execute_query('''
            SELECT * FROM telemetria
            WHERE vehiculo_id = ?
            ORDER BY timestamp DESC
            LIMIT ?
        ''', (vehiculo_id, limit))
        return [dict(row) for row in rows]

    @staticmethod
    def create(data):
        """Insertar registro de telemetría"""
        # Construir query dinámicamente basado en las columnas presentes
        columnas = [col for col in data.keys() if col in Telemetria.COLUMNAS]
        placeholders = ','.join(['?' for _ in columnas])
        query = f"INSERT INTO telemetria ({','.join(columnas)}) VALUES ({placeholders})"

        params = tuple(data[col] for col in columnas)
        return execute_query(query, params, fetch=False)

    @staticmethod
    def get_stats(vehiculo_id, fecha_inicio=None, fecha_fin=None):
        """Obtener estadísticas de telemetría"""
        query = '''
            SELECT
                COUNT(*) as total_registros,
                AVG(rpm) as rpm_promedio,
                MAX(rpm) as rpm_maximo,
                AVG(velocidad) as velocidad_promedio,
                MAX(velocidad) as velocidad_maxima,
                AVG(temperatura_motor) as temp_motor_promedio,
                MAX(temperatura_motor) as temp_motor_maxima,
                AVG(consumo_instantaneo) as consumo_promedio,
                AVG(nivel_combustible) as nivel_combustible_promedio,
                MAX(odometro) - MIN(odometro) as km_recorridos
            FROM telemetria
            WHERE vehiculo_id = ?
        '''
        params = [vehiculo_id]

        if fecha_inicio:
            query += ' AND timestamp >= ?'
            params.append(fecha_inicio)
        if fecha_fin:
            query += ' AND timestamp <= ?'
            params.append(fecha_fin)

        rows = execute_query(query, tuple(params))
        return dict(rows[0]) if rows else {}


class Mantenimiento:
    """Modelo para mantenimientos"""

    @staticmethod
    def get_by_vehiculo(vehiculo_id):
        """Obtener mantenimientos de un vehículo"""
        rows = execute_query('''
            SELECT * FROM mantenimientos
            WHERE vehiculo_id = ?
            ORDER BY fecha DESC
        ''', (vehiculo_id,))
        return [dict(row) for row in rows]

    @staticmethod
    def get_all():
        """Obtener todos los mantenimientos"""
        rows = execute_query('''
            SELECT m.*, v.matricula, v.marca, v.modelo
            FROM mantenimientos m
            JOIN vehiculos v ON m.vehiculo_id = v.id
            ORDER BY m.fecha DESC
        ''')
        return [dict(row) for row in rows]

    @staticmethod
    def get_proximos(limite_km=1000):
        """Obtener próximos mantenimientos programados"""
        rows = execute_query('''
            SELECT m.*, v.matricula, v.marca, v.modelo, v.km_actuales,
                   (m.proximo_mantenimiento_km - v.km_actuales) as km_restantes
            FROM mantenimientos m
            JOIN vehiculos v ON m.vehiculo_id = v.id
            WHERE m.proximo_mantenimiento_km IS NOT NULL
              AND (m.proximo_mantenimiento_km - v.km_actuales) <= ?
              AND (m.proximo_mantenimiento_km - v.km_actuales) > 0
            ORDER BY km_restantes ASC
        ''', (limite_km,))
        return [dict(row) for row in rows]

    @staticmethod
    def create(data):
        """Crear mantenimiento"""
        query = '''
            INSERT INTO mantenimientos
            (vehiculo_id, fecha, tipo, descripcion, km_realizacion, coste, taller, proximo_mantenimiento_km, notas)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        '''
        params = (
            data['vehiculo_id'],
            data.get('fecha', datetime.now().isoformat()),
            data['tipo'],
            data['descripcion'],
            data['km_realizacion'],
            data.get('coste', 0),
            data.get('taller', ''),
            data.get('proximo_mantenimiento_km'),
            data.get('notas', '')
        )
        return execute_query(query, params, fetch=False)

    @staticmethod
    def get_coste_total(vehiculo_id):
        """Obtener coste total de mantenimientos de un vehículo"""
        rows = execute_query('''
            SELECT SUM(coste) as total
            FROM mantenimientos
            WHERE vehiculo_id = ?
        ''', (vehiculo_id,))
        return rows[0]['total'] if rows and rows[0]['total'] else 0


class Alerta:
    """Modelo para alertas"""

    @staticmethod
    def get_all(solo_activas=False):
        """Obtener todas las alertas"""
        query = '''
            SELECT a.*, v.matricula, v.marca, v.modelo
            FROM alertas a
            JOIN vehiculos v ON a.vehiculo_id = v.id
        '''
        if solo_activas:
            query += ' WHERE a.resuelta = 0'

        query += ' ORDER BY a.timestamp DESC'

        rows = execute_query(query)
        return [dict(row) for row in rows]

    @staticmethod
    def get_by_vehiculo(vehiculo_id, solo_activas=False):
        """Obtener alertas de un vehículo"""
        query = 'SELECT * FROM alertas WHERE vehiculo_id = ?'
        params = [vehiculo_id]

        if solo_activas:
            query += ' AND resuelta = 0'

        query += ' ORDER BY timestamp DESC'

        rows = execute_query(query, tuple(params))
        return [dict(row) for row in rows]

    @staticmethod
    def create(vehiculo_id, tipo, severidad, mensaje):
        """Crear alerta"""
        query = '''
            INSERT INTO alertas (vehiculo_id, tipo, severidad, mensaje)
            VALUES (?, ?, ?, ?)
        '''
        return execute_query(query, (vehiculo_id, tipo, severidad, mensaje), fetch=False)

    @staticmethod
    def resolver(alerta_id):
        """Marcar alerta como resuelta"""
        execute_query('UPDATE alertas SET resuelta = 1 WHERE id = ?', (alerta_id,), fetch=False)
        return True

    @staticmethod
    def get_count_by_severidad():
        """Contar alertas activas por severidad"""
        rows = execute_query('''
            SELECT severidad, COUNT(*) as count
            FROM alertas
            WHERE resuelta = 0
            GROUP BY severidad
        ''')
        return {row['severidad']: row['count'] for row in rows}
