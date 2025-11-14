#!/usr/bin/env python3
"""
Script de inicialización de la base de datos
Crea las tablas y opcionalmente inserta datos de ejemplo
"""

import sys
from database import init_database
from models import Vehiculo, Telemetria, Mantenimiento, Alerta
from datetime import datetime, timedelta
import random

def crear_datos_ejemplo():
    """Crear datos de ejemplo para testing"""
    print("\n=== Creando datos de ejemplo ===")

    # Crear vehículos de ejemplo
    vehiculos_ejemplo = [
        {
            'matricula': '1234ABC',
            'marca': 'Tesla',
            'modelo': 'Model 3',
            'año': 2022,
            'tipo_motor': 'electrico',
            'km_actuales': 15000,
            'estado': 'activo'
        },
        {
            'matricula': '5678DEF',
            'marca': 'Toyota',
            'modelo': 'Prius',
            'año': 2021,
            'tipo_motor': 'hibrido',
            'km_actuales': 28000,
            'estado': 'activo'
        },
        {
            'matricula': '9012GHI',
            'marca': 'Mercedes',
            'modelo': 'Sprinter 316 CDI',
            'año': 2020,
            'tipo_motor': 'diesel',
            'km_actuales': 95000,
            'estado': 'activo'
        },
        {
            'matricula': '3456JKL',
            'marca': 'Ford',
            'modelo': 'Transit Custom',
            'año': 2019,
            'tipo_motor': 'diesel',
            'km_actuales': 120000,
            'estado': 'taller'
        },
        {
            'matricula': '7890MNO',
            'marca': 'Volkswagen',
            'modelo': 'Golf GTI',
            'año': 2023,
            'tipo_motor': 'gasolina',
            'km_actuales': 8000,
            'estado': 'activo'
        },
        {
            'matricula': '2468PQR',
            'marca': 'Caterpillar',
            'modelo': 'CAT 320',
            'año': 2018,
            'tipo_motor': 'industrial',
            'km_actuales': 0,  # La maquinaria usa horas
            'estado': 'activo'
        }
    ]

    print("\nInsertando vehículos...")
    for v in vehiculos_ejemplo:
        vid = Vehiculo.create(v)
        print(f"  ✓ Vehículo creado: {v['marca']} {v['modelo']} ({v['matricula']}) - ID: {vid}")

    # Obtener todos los vehículos creados
    vehiculos = Vehiculo.get_all()

    # Crear telemetría de ejemplo para cada vehículo
    print("\nGenerando telemetría de ejemplo...")
    for vehiculo in vehiculos:
        tipo_motor = vehiculo['tipo_motor']
        vehiculo_id = vehiculo['id']

        # Generar 20 registros de telemetría en los últimos 7 días
        for i in range(20):
            timestamp = datetime.now() - timedelta(days=random.randint(0, 7), hours=random.randint(0, 23))

            telemetria_data = {
                'vehiculo_id': vehiculo_id,
                'timestamp': timestamp.isoformat(),
                'latitud': 40.4168 + random.uniform(-0.5, 0.5),  # Madrid aprox.
                'longitud': -3.7038 + random.uniform(-0.5, 0.5),
            }

            if tipo_motor == 'electrico':
                # Tesla Model 3
                telemetria_data.update({
                    'velocidad': random.uniform(0, 120),
                    'bateria_ev_soc': random.uniform(20, 95),
                    'bateria_ev_voltaje': random.uniform(350, 400),
                    'bateria_ev_corriente': random.uniform(-50, 200),
                    'bateria_ev_temperatura_media': random.uniform(20, 35),
                    'bateria_ev_salud': random.uniform(95, 100),
                    'autonomia_restante': random.uniform(50, 400),
                    'consumo_electrico': random.uniform(12, 18),
                    'motor_electrico_principal_rpm': random.uniform(0, 8000),
                    'motor_electrico_principal_temperatura': random.uniform(40, 70),
                    'cargador_estado': random.choice(['desconectado', 'conectado', 'cargando']),
                    'odometro': vehiculo['km_actuales'] + i * 10
                })

            elif tipo_motor == 'hibrido':
                # Toyota Prius
                telemetria_data.update({
                    'rpm': random.uniform(800, 4000),
                    'velocidad': random.uniform(0, 110),
                    'temperatura_motor': random.uniform(85, 95),
                    'nivel_combustible': random.uniform(20, 90),
                    'consumo_instantaneo': random.uniform(3.5, 6.5),
                    'voltaje_bateria': random.uniform(12, 14),
                    'bateria_hibrida_soc': random.uniform(40, 80),
                    'bateria_hibrida_voltaje': random.uniform(200, 250),
                    'bateria_hibrida_temperatura': random.uniform(25, 40),
                    'modo_hibrido': random.choice(['electrico', 'hibrido', 'combustion']),
                    'energia_regenerada': random.uniform(0, 5),
                    'odometro': vehiculo['km_actuales'] + i * 15
                })

            elif tipo_motor == 'diesel':
                # Mercedes Sprinter o Ford Transit
                telemetria_data.update({
                    'rpm': random.uniform(800, 3500),
                    'velocidad': random.uniform(0, 90),
                    'temperatura_motor': random.uniform(80, 95),
                    'presion_aceite': random.uniform(30, 60),
                    'nivel_combustible': random.uniform(15, 85),
                    'consumo_instantaneo': random.uniform(7, 12),
                    'voltaje_bateria': random.uniform(12, 14.5),
                    'presion_turbo': random.uniform(0.8, 2.2),
                    'temperatura_turbo': random.uniform(200, 600),
                    # PIDs específicos diesel
                    'egr_posicion': random.uniform(0, 100),
                    'dpf_nivel_hollin': random.uniform(10, 40),
                    'dpf_temperatura_entrada': random.uniform(200, 400),
                    'scr_nivel_adblue': random.uniform(30, 100),
                    'odometro': vehiculo['km_actuales'] + i * 20
                })

            elif tipo_motor == 'gasolina':
                # VW Golf GTI
                telemetria_data.update({
                    'rpm': random.uniform(800, 6000),
                    'velocidad': random.uniform(0, 140),
                    'temperatura_motor': random.uniform(85, 98),
                    'presion_aceite': random.uniform(25, 55),
                    'nivel_combustible': random.uniform(20, 90),
                    'consumo_instantaneo': random.uniform(6, 10),
                    'voltaje_bateria': random.uniform(12, 14.2),
                    'presion_turbo': random.uniform(0, 1.8),
                    'o2_sensor_b1s1': random.uniform(0.1, 0.9),
                    'lambda': random.uniform(0.97, 1.03),
                    'odometro': vehiculo['km_actuales'] + i * 12
                })

            elif tipo_motor == 'industrial':
                # CAT 320
                telemetria_data.update({
                    'rpm': random.uniform(800, 2200),
                    'temperatura_motor': random.uniform(80, 95),
                    'presion_aceite': random.uniform(35, 70),
                    'nivel_combustible': random.uniform(20, 95),
                    'horas_motor': vehiculo['km_actuales'] + i * 0.5,
                    'presion_hidraulica': random.uniform(180, 250),
                    'temperatura_hidraulica': random.uniform(40, 70),
                    'nivel_hidraulico': random.uniform(70, 100),
                    'pto_rpm': random.uniform(0, 1800),
                    'pto_activo': random.choice([True, False])
                })

            Telemetria.create(telemetria_data)

        print(f"  ✓ Telemetría creada para {vehiculo['matricula']}")

    # Crear mantenimientos de ejemplo
    print("\nCreando mantenimientos de ejemplo...")
    mantenimientos_ejemplo = [
        {
            'vehiculo_id': 1,  # Tesla
            'fecha': (datetime.now() - timedelta(days=30)).isoformat(),
            'tipo': 'preventivo',
            'descripcion': 'Revisión de frenos y neumáticos',
            'km_realizacion': 14500,
            'coste': 180.50,
            'taller': 'Tesla Service Center',
            'proximo_mantenimiento_km': 20000,
            'notas': 'Todo en perfecto estado'
        },
        {
            'vehiculo_id': 2,  # Prius
            'fecha': (datetime.now() - timedelta(days=45)).isoformat(),
            'tipo': 'preventivo',
            'descripcion': 'Cambio de aceite y filtros',
            'km_realizacion': 27000,
            'coste': 125.00,
            'taller': 'Toyota Oficial',
            'proximo_mantenimiento_km': 37000,
            'notas': 'Batería híbrida OK'
        },
        {
            'vehiculo_id': 3,  # Sprinter
            'fecha': (datetime.now() - timedelta(days=60)).isoformat(),
            'tipo': 'correctivo',
            'descripcion': 'Reparación sistema AdBlue',
            'km_realizacion': 92000,
            'coste': 450.00,
            'taller': 'Mercedes Vans',
            'proximo_mantenimiento_km': 100000,
            'notas': 'Sensor reemplazado'
        },
        {
            'vehiculo_id': 4,  # Transit
            'fecha': (datetime.now() - timedelta(days=5)).isoformat(),
            'tipo': 'correctivo',
            'descripcion': 'Regeneración DPF y limpieza EGR',
            'km_realizacion': 119500,
            'coste': 680.00,
            'taller': 'Ford Service',
            'proximo_mantenimiento_km': 130000,
            'notas': 'En taller. Pendiente prueba'
        },
        {
            'vehiculo_id': 5,  # Golf
            'fecha': (datetime.now() - timedelta(days=90)).isoformat(),
            'tipo': 'revision',
            'descripcion': 'Primera revisión oficial',
            'km_realizacion': 5000,
            'coste': 200.00,
            'taller': 'VW Oficial',
            'proximo_mantenimiento_km': 15000,
            'notas': 'Garantía vigente'
        }
    ]

    for m in mantenimientos_ejemplo:
        mid = Mantenimiento.create(m)
        print(f"  ✓ Mantenimiento creado para vehículo ID {m['vehiculo_id']} - ID: {mid}")

    # Crear alertas de ejemplo
    print("\nCreando alertas de ejemplo...")
    alertas_ejemplo = [
        {
            'vehiculo_id': 3,
            'tipo': 'temperatura',
            'severidad': 'warning',
            'mensaje': 'Temperatura del motor alta (102°C)',
            'resuelta': False
        },
        {
            'vehiculo_id': 4,
            'tipo': 'dtc',
            'severidad': 'critical',
            'mensaje': 'Código de error P2002: Eficiencia DPF por debajo del umbral',
            'resuelta': False
        },
        {
            'vehiculo_id': 3,
            'tipo': 'mantenimiento',
            'severidad': 'info',
            'mensaje': 'Próximo mantenimiento en 500 km',
            'resuelta': False
        },
        {
            'vehiculo_id': 2,
            'tipo': 'presion',
            'severidad': 'warning',
            'mensaje': 'Presión neumático delantero izquierdo baja (1.8 bar)',
            'resuelta': True
        },
        {
            'vehiculo_id': 1,
            'tipo': 'bateria',
            'severidad': 'info',
            'mensaje': 'Batería al 15%, recarga recomendada',
            'resuelta': True
        }
    ]

    for a in alertas_ejemplo:
        aid = Alerta.create(a['vehiculo_id'], a['tipo'], a['severidad'], a['mensaje'])
        if a['resuelta']:
            Alerta.resolver(aid)
        print(f"  ✓ Alerta creada para vehículo ID {a['vehiculo_id']} - ID: {aid}")

    print("\n✅ Datos de ejemplo creados correctamente\n")


def main():
    """Función principal"""
    print("=" * 60)
    print("  INICIALIZACIÓN DE BASE DE DATOS - GESTIÓN DE FLOTAS")
    print("=" * 60)

    # Inicializar estructura de base de datos
    print("\nCreando estructura de base de datos...")
    init_database()

    # Preguntar si crear datos de ejemplo
    if len(sys.argv) > 1 and sys.argv[1] == '--con-datos':
        crear_datos_ejemplo()
    else:
        respuesta = input("\n¿Desea crear datos de ejemplo? (s/n): ")
        if respuesta.lower() in ['s', 'si', 'sí', 'yes', 'y']:
            crear_datos_ejemplo()

    print("\n" + "=" * 60)
    print("  ✅ Inicialización completada")
    print("=" * 60)
    print("\nPuede iniciar la aplicación con: python app.py\n")


if __name__ == '__main__':
    main()
