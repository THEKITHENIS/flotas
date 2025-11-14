import sqlite3
from contextlib import contextmanager
import os

DATABASE_PATH = os.path.join(os.path.dirname(__file__), 'flota.db')

@contextmanager
def get_db():
    """Context manager para conexión a la base de datos"""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

def init_database():
    """Inicializa la base de datos con todas las tablas"""
    with get_db() as conn:
        cursor = conn.cursor()

        # Tabla de vehículos
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS vehiculos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                matricula TEXT UNIQUE NOT NULL,
                marca TEXT NOT NULL,
                modelo TEXT NOT NULL,
                año INTEGER NOT NULL,
                tipo_motor TEXT NOT NULL CHECK(tipo_motor IN ('electrico', 'hibrido', 'gasolina', 'diesel', 'industrial')),
                km_actuales REAL DEFAULT 0,
                fecha_alta TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                estado TEXT DEFAULT 'activo' CHECK(estado IN ('activo', 'taller', 'inactivo'))
            )
        ''')

        # Tabla de telemetría (extensa con todos los PIDs)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS telemetria (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                vehiculo_id INTEGER NOT NULL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                latitud REAL,
                longitud REAL,

                -- PIDs Motor General
                rpm REAL,
                velocidad REAL,
                carga_motor REAL,
                throtle_position REAL,
                presion_multiple_admision REAL,
                maf REAL,
                tiempo_funcionamiento INTEGER,

                -- Temperatura
                temperatura_motor REAL,
                temperatura_aceite REAL,
                temperatura_admision REAL,
                temperatura_catalizador REAL,

                -- Combustible
                nivel_combustible REAL,
                consumo_instantaneo REAL,
                presion_combustible REAL,
                trim_combustible_corto REAL,
                trim_combustible_largo REAL,

                -- Aceite y Presiones
                presion_aceite REAL,
                vida_aceite_restante REAL,

                -- Turbo
                presion_turbo REAL,
                temperatura_turbo REAL,

                -- Sistema Eléctrico
                voltaje_bateria REAL,
                corriente_bateria REAL,
                voltaje_alternador REAL,

                -- Emisiones Diesel
                egr_posicion REAL,
                egr_error REAL,
                egr_temperatura REAL,
                dpf_presion_diferencial REAL,
                dpf_temperatura_entrada REAL,
                dpf_temperatura_salida REAL,
                dpf_nivel_hollin REAL,
                dpf_distancia_regeneracion REAL,
                dpf_regeneraciones_totales INTEGER,
                scr_nivel_adblue REAL,
                scr_temperatura REAL,
                nox_sensor_antes REAL,
                nox_sensor_despues REAL,

                -- Emisiones Gasolina
                o2_sensor_b1s1 REAL,
                o2_sensor_b1s2 REAL,
                o2_sensor_b2s1 REAL,
                o2_sensor_b2s2 REAL,
                lambda REAL,

                -- Vehículos Híbridos
                bateria_hibrida_soc REAL,
                bateria_hibrida_voltaje REAL,
                bateria_hibrida_corriente REAL,
                bateria_hibrida_temperatura REAL,
                bateria_hibrida_salud REAL,
                motor_electrico_rpm REAL,
                motor_electrico_torque REAL,
                motor_electrico_temperatura REAL,
                modo_hibrido TEXT,
                energia_regenerada REAL,
                inversor_temperatura REAL,

                -- Vehículos Eléctricos
                bateria_ev_soc REAL,
                bateria_ev_voltaje REAL,
                bateria_ev_corriente REAL,
                bateria_ev_temperatura_min REAL,
                bateria_ev_temperatura_max REAL,
                bateria_ev_temperatura_media REAL,
                bateria_ev_salud REAL,
                bateria_ev_capacidad_actual REAL,
                bateria_ev_capacidad_total REAL,
                bateria_ev_ciclos_carga INTEGER,
                autonomia_restante REAL,
                consumo_electrico REAL,
                motor_electrico_principal_rpm REAL,
                motor_electrico_principal_temperatura REAL,
                motor_electrico_principal_potencia REAL,
                motor_electrico_trasero_rpm REAL,
                motor_electrico_trasero_temperatura REAL,
                cargador_estado TEXT,
                cargador_potencia REAL,
                cargador_voltaje REAL,
                cargador_corriente REAL,
                temperatura_electronica_potencia REAL,

                -- Transmisión
                marcha_actual INTEGER,
                temperatura_transmision REAL,
                presion_transmision REAL,

                -- Frenos
                presion_freno REAL,
                desgaste_pastillas_delanteras REAL,
                desgaste_pastillas_traseras REAL,
                temperatura_frenos_delanteros REAL,
                temperatura_frenos_traseros REAL,

                -- Neumáticos TPMS
                presion_neumatico_df REAL,
                presion_neumatico_di REAL,
                presion_neumatico_tf REAL,
                presion_neumatico_ti REAL,
                temperatura_neumatico_df REAL,
                temperatura_neumatico_di REAL,
                temperatura_neumatico_tf REAL,
                temperatura_neumatico_ti REAL,

                -- Sistemas Avanzados
                abs_activo BOOLEAN,
                esp_activo BOOLEAN,
                control_traccion_activo BOOLEAN,
                airbag_estado TEXT,

                -- Diagnóstico
                dtc_codes TEXT,
                mil_estado BOOLEAN,
                numero_dtcs INTEGER,

                -- Maquinaria Industrial
                horas_motor REAL,
                presion_hidraulica REAL,
                temperatura_hidraulica REAL,
                nivel_hidraulico REAL,
                pto_rpm REAL,
                pto_activo BOOLEAN,

                -- Otros
                odometro REAL,
                distancia_viaje REAL,
                altitud REAL,
                pendiente REAL,
                aceleracion_x REAL,
                aceleracion_y REAL,
                aceleracion_z REAL,

                -- Flexibilidad
                datos_json TEXT,

                FOREIGN KEY (vehiculo_id) REFERENCES vehiculos(id) ON DELETE CASCADE
            )
        ''')

        # Índices para mejorar rendimiento de consultas
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_telemetria_vehiculo ON telemetria(vehiculo_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_telemetria_timestamp ON telemetria(timestamp)')

        # Tabla de mantenimientos
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS mantenimientos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                vehiculo_id INTEGER NOT NULL,
                fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                tipo TEXT NOT NULL CHECK(tipo IN ('preventivo', 'correctivo', 'revision')),
                descripcion TEXT NOT NULL,
                km_realizacion REAL NOT NULL,
                coste REAL DEFAULT 0,
                taller TEXT,
                proximo_mantenimiento_km REAL,
                notas TEXT,
                FOREIGN KEY (vehiculo_id) REFERENCES vehiculos(id) ON DELETE CASCADE
            )
        ''')

        cursor.execute('CREATE INDEX IF NOT EXISTS idx_mantenimientos_vehiculo ON mantenimientos(vehiculo_id)')

        # Tabla de alertas
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS alertas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                vehiculo_id INTEGER NOT NULL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                tipo TEXT NOT NULL CHECK(tipo IN ('temperatura', 'presion', 'consumo', 'dtc', 'mantenimiento', 'bateria', 'otros')),
                severidad TEXT NOT NULL CHECK(severidad IN ('info', 'warning', 'critical')),
                mensaje TEXT NOT NULL,
                resuelta BOOLEAN DEFAULT 0,
                FOREIGN KEY (vehiculo_id) REFERENCES vehiculos(id) ON DELETE CASCADE
            )
        ''')

        cursor.execute('CREATE INDEX IF NOT EXISTS idx_alertas_vehiculo ON alertas(vehiculo_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_alertas_resuelta ON alertas(resuelta)')

        conn.commit()
        print("Base de datos inicializada correctamente")

def execute_query(query, params=None, fetch=True):
    """Ejecuta una query y retorna los resultados"""
    with get_db() as conn:
        cursor = conn.cursor()
        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)

        if fetch:
            return cursor.fetchall()
        return cursor.lastrowid

def execute_many(query, params_list):
    """Ejecuta múltiples inserts de forma eficiente"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.executemany(query, params_list)
        return cursor.rowcount
