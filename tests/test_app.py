import json
from pathlib import Path
from src.iot_simulator import simular_telemetria_lote

def test_base_datos_ingredientes():
    ruta = Path(__file__).parent.parent / "data" / "ingredientes.json"
    assert ruta.exists()
    with open(ruta, "r", encoding="utf-8") as f:
        datos = json.load(f)
    assert len(datos) > 0
    assert "costo_kg_soles" in datos[0]

def test_simulador_iot():
    df = simular_telemetria_lote(temp_objetivo=150.0, humedad_max=40.0, pasos=5)
    assert len(df) == 5
    assert "Temperatura (°C)" in df.columns