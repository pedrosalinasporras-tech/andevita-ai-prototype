import random
import pandas as pd

def simular_telemetria_lote(temp_objetivo: float, humedad_max: float, pasos: int = 15) -> pd.DataFrame:
    """
    Simula lecturas de sensores IoT en la planta piloto durante un lote de prueba.
    Evalúa si las condiciones cumplen con los parámetros ideales definidos por la IA.
    """
    registros = []
    peso_objetivo = 100.0  

    for minuto in range(1, pasos + 1):
        temp_actual = round(temp_objetivo + random.uniform(-2.5, 3.2), 1)
        humedad_actual = round(humedad_max - random.uniform(-1.5, 6.0), 1)
        peso_actual = round(peso_objetivo + random.uniform(-0.3, 0.3), 2)

        
        alerta = "Óptimo"
        if temp_actual > temp_objetivo + 2.5 or humedad_actual > humedad_max:
            alerta = "Alerta: Fuera de rango"

        registros.append({
            "Minuto": minuto,
            "Temperatura (°C)": temp_actual,
            "Humedad (%)": humedad_actual,
            "Peso Lote (kg)": peso_actual,
            "Estado Sensor": alerta
        })

    return pd.DataFrame(registros)