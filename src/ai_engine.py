import json
import os
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

load_dotenv()

class IngredienteFormula(BaseModel):
    nombre: str = Field(description="Nombre exacto del ingrediente de la base de datos")
    porcentaje: float = Field(description="Porcentaje en la mezcla (la suma total debe ser 100)")
    costo_aporte_soles: float = Field(description="Costo en soles para 1 kg de producto final")

class ParametrosIoT(BaseModel):
    temperatura_objetivo_c: float = Field(description="Temperatura ideal de horneado o mezclado en °C")
    humedad_maxima_pct: float = Field(description="Humedad relativa máxima permitida en planta (%)")
    tiempo_proceso_min: int = Field(description="Tiempo estimado de fabricación en minutos")

class PropuestaFormulacion(BaseModel):
    nombre_producto: str
    descripcion_comercial: str
    ingredientes: list[IngredienteFormula]
    costo_total_kg_soles: float
    proteina_total_100g: float
    calorias_total_100g: float
    justificacion_tecnica: str
    parametros_planta_iot: ParametrosIoT

def generar_formulacion(objetivo: str, formato: str, costo_max_kg: float, restricciones: str) -> dict:
    ruta_db = Path(__file__).parent.parent / "data" / "ingredientes.json"
    with open(ruta_db, "r", encoding="utf-8") as f:
        inventario = json.load(f)

    client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

    system_prompt = f"""
    Eres el Ingeniero Jefe de Investigación y Desarrollo (I+D) de AndeVita Foods S.A.C. en Lima, Perú.
    Tu tarea es diseñar formulaciones de alimentos 100% naturales usando ÚNICAMENTE este inventario real:
    {json.dumps(inventario, ensure_ascii=False)}

    REGLAS OBLIGATORIAS:
    1. La suma de los porcentajes de los ingredientes seleccionados debe ser exactamente 100.0%.
    2. Calcula con precisión matemática el costo por kg y el aporte proteico/calórico según los datos entregados.
    3. Respeta estrictamente el presupuesto máximo por kg y las restricciones alimentarias.
    4. Define los parámetros ideales de temperatura y humedad para que los sensores IoT de la planta piloto validen el lote.
    """

    user_prompt = f"""
    Diseña una formulación óptima con los siguientes requerimientos del especialista:
    - Formato del producto: {formato}
    - Objetivo nutricional/funcional: {objetivo}
    - Costo máximo permitido por kg: S/ {costo_max_kg}
    - Restricciones adicionales: {restricciones}
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=user_prompt,
        config=types.GenerateContentConfig(
            system_instruction=system_prompt,
            response_mime_type="application/json",
            response_schema=PropuestaFormulacion,
            temperature=0.2,
        ),
    )

    return json.loads(response.text)