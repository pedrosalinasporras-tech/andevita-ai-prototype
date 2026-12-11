import json
from datetime import datetime
from pathlib import Path

RUTA_HISTORIAL = Path(__file__).parent.parent / "data" / "historial_formulas.json"

def guardar_en_historial(formula: dict, estado_lote: str) -> None:
    """Automatiza el registro de formulaciones aprobadas en la base de datos central."""
    historial = cargar_historial()
    
    registro = {
        "fecha_aprobacion": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "producto": formula["nombre_producto"],
        "costo_kg_soles": formula["costo_total_kg_soles"],
        "proteina_100g": formula["proteina_total_100g"],
        "calorias_100g": formula["calorias_total_100g"],
        "estado_piloto": estado_lote,
        "detalle_completo": formula
    }
    
    historial.insert(0, registro)
    with open(RUTA_HISTORIAL, "w", encoding="utf-8") as f:
        json.dump(historial, f, indent=2, ensure_ascii=False)

def cargar_historial() -> list:
    if not RUTA_HISTORIAL.exists():
        return []
    with open(RUTA_HISTORIAL, "r", encoding="utf-8") as f:
        return json.load(f)

def generar_ficha_tecnica_txt(formula: dict) -> str:
    """Genera automáticamente un reporte técnico listo para descargar."""
    lineas = [
        "====================================================",
        "ANDEVITA FOODS S.A.C. - FICHA TÉCNICA DE FORMULACIÓN",
        "Generado automáticamente por AndeVita AI (RPA)",
        "====================================================",
        f"Producto: {formula['nombre_producto']}",
        f"Descripción: {formula['descripcion_comercial']}",
        f"Costo Estimado: S/ {formula['costo_total_kg_soles']:.2f} / kg",
        f"Aporte Nutricional (100g): {formula['proteina_total_100g']}g Proteína | {formula['calorias_total_100g']} kcal",
        "\n--- COMPOSICIÓN DE SUPERALIMENTOS ---"
    ]
    for ing in formula["ingredientes"]:
        lineas.append(f"- {ing['nombre']}: {ing['porcentaje']}% (S/ {ing['costo_aporte_soles']:.2f})")
    
    iot = formula["parametros_planta_iot"]
    lineas.extend([
        "\n--- PARÁMETROS OBJETIVO PARA PLANTA (IoT) ---",
        f"- Temperatura objetivo: {iot['temperatura_objetivo_c']} °C",
        f"- Humedad máxima: {iot['humedad_maxima_pct']} %",
        f"- Tiempo de proceso: {iot['tiempo_proceso_min']} min",
        f"\nJustificación I+D: {formula['justificacion_tecnica']}",
        "===================================================="
    ])
    return "\n".join(lineas)