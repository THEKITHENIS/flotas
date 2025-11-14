"""
Servicio de integración con Google Gemini API
Para análisis predictivo de vehículos
"""

import os
import json
import logging
from models import Vehiculo, Telemetria, Mantenimiento, Alerta

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Variable para indicar si Gemini está disponible
GEMINI_AVAILABLE = False

try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    logger.warning("google-generativeai no está instalado. Instala con: pip install google-generativeai")

class GeminiService:
    """Servicio para análisis de vehículos con Gemini"""

    def __init__(self):
        self.api_key = os.getenv('GEMINI_API_KEY', '')
        self.model = None

        if GEMINI_AVAILABLE and self.api_key:
            try:
                genai.configure(api_key=self.api_key)
                self.model = genai.GenerativeModel('gemini-pro')
                logger.info("Gemini API configurada correctamente")
            except Exception as e:
                logger.error(f"Error al configurar Gemini API: {e}")
        elif not self.api_key:
            logger.warning("GEMINI_API_KEY no configurada en variables de entorno")

    def is_available(self):
        """Verifica si el servicio está disponible"""
        return GEMINI_AVAILABLE and self.model is not None

    def analizar_vehiculo(self, vehiculo_id):
        """
        Analiza un vehículo usando IA
        Retorna diagnóstico, predicciones y recomendaciones
        """
        if not self.is_available():
            return {
                'error': True,
                'mensaje': 'Servicio de IA no disponible. Configure GEMINI_API_KEY en el archivo .env'
            }

        try:
            # Obtener información del vehículo
            vehiculo = Vehiculo.get_by_id(vehiculo_id)
            if not vehiculo:
                return {'error': True, 'mensaje': 'Vehículo no encontrado'}

            # Obtener últimos 100 registros de telemetría
            telemetria = Telemetria.get_latest(vehiculo_id, limit=100)

            # Obtener historial de mantenimientos
            mantenimientos = Mantenimiento.get_by_vehiculo(vehiculo_id)

            # Obtener alertas recientes (últimas 20)
            alertas = Alerta.get_by_vehiculo(vehiculo_id)[:20]

            # Construir el prompt para Gemini
            prompt = self._construir_prompt(vehiculo, telemetria, mantenimientos, alertas)

            # Enviar a Gemini
            response = self.model.generate_content(prompt)

            return {
                'error': False,
                'analisis': response.text,
                'vehiculo': f"{vehiculo['marca']} {vehiculo['modelo']}",
                'matricula': vehiculo['matricula']
            }

        except Exception as e:
            logger.error(f"Error en análisis Gemini: {e}")
            return {
                'error': True,
                'mensaje': f'Error al realizar análisis: {str(e)}'
            }

    def _construir_prompt(self, vehiculo, telemetria, mantenimientos, alertas):
        """Construye el prompt para enviar a Gemini"""

        # Preparar resumen de telemetría
        telemetria_resumen = self._resumir_telemetria(telemetria, vehiculo['tipo_motor'])

        # Preparar resumen de mantenimientos
        mantenimientos_texto = "\n".join([
            f"- {m['fecha'][:10]}: {m['tipo'].upper()} - {m['descripcion']} (KM: {m['km_realizacion']}, Coste: {m['coste']}€)"
            for m in mantenimientos[:10]  # Últimos 10
        ]) if mantenimientos else "Sin mantenimientos registrados"

        # Preparar resumen de alertas
        alertas_activas = [a for a in alertas if not a['resuelta']]
        alertas_texto = "\n".join([
            f"- [{a['severidad'].upper()}] {a['tipo']}: {a['mensaje']}"
            for a in alertas_activas[:10]  # Últimas 10 activas
        ]) if alertas_activas else "Sin alertas activas"

        prompt = f"""
Eres un experto en diagnóstico automotriz y gestión de flotas con amplia experiencia en vehículos {vehiculo['tipo_motor']}s.

INFORMACIÓN DEL VEHÍCULO:
- Marca y Modelo: {vehiculo['marca']} {vehiculo['modelo']}
- Año: {vehiculo['año']}
- Matrícula: {vehiculo['matricula']}
- Tipo de motor: {vehiculo['tipo_motor']}
- Kilometraje actual: {vehiculo['km_actuales']} km
- Estado: {vehiculo['estado']}

DATOS DE TELEMETRÍA (últimos 100 registros):
{telemetria_resumen}

HISTORIAL DE MANTENIMIENTOS:
{mantenimientos_texto}

ALERTAS ACTIVAS:
{alertas_texto}

Por favor, proporciona un análisis detallado que incluya:

1. **ESTADO GENERAL DEL VEHÍCULO**
   - Evaluación del estado actual basado en los datos
   - Comparación con los estándares esperados para este tipo de vehículo y kilometraje

2. **PROBLEMAS DETECTADOS**
   - Identificación de anomalías en los datos de telemetría
   - Análisis de las alertas activas y su gravedad
   - Evaluación de patrones preocupantes

3. **PREDICCIÓN DE FALLOS POTENCIALES**
   - Componentes que podrían fallar próximamente basado en los datos
   - Estimación de tiempo/kilometraje hasta posibles fallos
   - Priorización de riesgos

4. **RECOMENDACIONES DE MANTENIMIENTO**
   - Acciones preventivas recomendadas
   - Mantenimientos que deberían programarse
   - Revisiones específicas según el tipo de motor
   - Estimación de costes aproximados

5. **ANÁLISIS DE PATRONES DE USO**
   - Evaluación del estilo de conducción
   - Eficiencia energética/consumo
   - Recomendaciones para optimizar el uso

Sé específico, técnico pero comprensible, y prioriza la seguridad.
"""

        return prompt

    def _resumir_telemetria(self, telemetria, tipo_motor):
        """Resume los datos de telemetría de forma legible"""
        if not telemetria:
            return "Sin datos de telemetría disponibles"

        # Extraer valores relevantes según tipo de motor
        resumen = []

        # Estadísticas generales
        if tipo_motor in ['gasolina', 'diesel', 'hibrido']:
            rpms = [t['rpm'] for t in telemetria if t.get('rpm')]
            velocidades = [t['velocidad'] for t in telemetria if t.get('velocidad')]
            temps_motor = [t['temperatura_motor'] for t in telemetria if t.get('temperatura_motor')]
            niveles_combustible = [t['nivel_combustible'] for t in telemetria if t.get('nivel_combustible')]

            if rpms:
                resumen.append(f"- RPM: promedio {sum(rpms)/len(rpms):.0f}, máximo {max(rpms):.0f}")
            if velocidades:
                resumen.append(f"- Velocidad: promedio {sum(velocidades)/len(velocidades):.0f} km/h, máxima {max(velocidades):.0f} km/h")
            if temps_motor:
                resumen.append(f"- Temperatura motor: promedio {sum(temps_motor)/len(temps_motor):.1f}°C, máxima {max(temps_motor):.1f}°C")
            if niveles_combustible:
                resumen.append(f"- Nivel combustible: promedio {sum(niveles_combustible)/len(niveles_combustible):.1f}%")

        if tipo_motor == 'electrico':
            socs = [t['bateria_ev_soc'] for t in telemetria if t.get('bateria_ev_soc')]
            autonomias = [t['autonomia_restante'] for t in telemetria if t.get('autonomia_restante')]
            consumos = [t['consumo_electrico'] for t in telemetria if t.get('consumo_electrico')]

            if socs:
                resumen.append(f"- Estado de carga batería: promedio {sum(socs)/len(socs):.1f}%, mínimo {min(socs):.1f}%")
            if autonomias:
                resumen.append(f"- Autonomía: promedio {sum(autonomias)/len(autonomias):.0f} km")
            if consumos:
                resumen.append(f"- Consumo eléctrico: promedio {sum(consumos)/len(consumos):.1f} kWh/100km")

        if tipo_motor == 'hibrido':
            socs_hibrido = [t['bateria_hibrida_soc'] for t in telemetria if t.get('bateria_hibrida_soc')]
            modos = [t['modo_hibrido'] for t in telemetria if t.get('modo_hibrido')]

            if socs_hibrido:
                resumen.append(f"- Batería híbrida SOC: promedio {sum(socs_hibrido)/len(socs_hibrido):.1f}%")
            if modos:
                modo_counts = {}
                for modo in modos:
                    modo_counts[modo] = modo_counts.get(modo, 0) + 1
                resumen.append(f"- Distribución de modos: {modo_counts}")

        # Alertas en telemetría
        presiones_aceite = [t['presion_aceite'] for t in telemetria if t.get('presion_aceite')]
        if presiones_aceite:
            min_presion = min(presiones_aceite)
            if min_presion < 25:
                resumen.append(f"⚠️ Presión aceite baja detectada: mínimo {min_presion:.1f} PSI")

        dtc_codes = [t['dtc_codes'] for t in telemetria if t.get('dtc_codes')]
        if dtc_codes:
            resumen.append(f"⚠️ Códigos DTC detectados en {len(dtc_codes)} registros")

        return "\n".join(resumen) if resumen else "Datos insuficientes para análisis"

# Instancia global del servicio
gemini_service = GeminiService()
