"""
Genera web/data.json automáticamente a partir de data/encuesta_transporte_ficct.csv
y los resúmenes oficiales en output/tablas/ para la aplicación web estática en Vercel.

Uso:
    ./venv/bin/python scripts/generar_web_data.py
"""

from pathlib import Path
import json
import pandas as pd

RUTA_BASE = Path(__file__).resolve().parent.parent
RUTA_CSV = RUTA_BASE / "data" / "encuesta_transporte_ficct.csv"
DIR_TABLAS = RUTA_BASE / "output" / "tablas"
RUTA_SALIDA = RUTA_BASE / "web" / "data.json"


def _cargar_csv_como_lista(ruta: Path) -> list[dict]:
    """Lee un CSV y lo convierte en lista de diccionarios nativos de Python."""
    if not ruta.exists():
        return []
    df = pd.read_csv(ruta)
    return json.loads(df.to_json(orient="records", force_ascii=False))


def main() -> None:
    if not RUTA_CSV.exists():
        raise FileNotFoundError(f"No se encontró el dataset base: {RUTA_CSV}")

    df = pd.read_csv(RUTA_CSV)
    registros = json.loads(df.to_json(orient="records", force_ascii=False))

    payload = {
        "metadata": {
            "titulo": "Análisis Estadístico del Transporte Estudiantil — FICCT (UAGRM)",
            "asignatura": "Probabilidad y Estadística I (MAT 202)",
            "facultad": "Facultad de Ingeniería en Ciencias de la Computación y Telecomunicaciones (FICCT - UAGRM)",
            "docente": "Ing. Diego Antequera Virhuez",
            "integrantes": [
                {"nombre": "Saul Pedrazas Yepez", "registro": "226017885", "pestana": 1},
                {"nombre": "Oscar Alejandro Nava Orihuela", "registro": "226037215", "pestana": 2},
                {"nombre": "Matías Cesar Montaño Salamanca", "registro": "226037150", "pestana": 3},
                {"nombre": "Fabricio Lupati Azurduy", "registro": "226111652", "pestana": 4},
            ],
            "n": len(df),
            "fuente": "data/encuesta_transporte_ficct.csv",
        },
        "registros": registros,
        "tablas_referencia": {
            "frecuencias_medio_transporte": _cargar_csv_como_lista(DIR_TABLAS / "tabla_01_frecuencias_medio_transporte.csv"),
            "frecuencias_anillo": _cargar_csv_como_lista(DIR_TABLAS / "tabla_02_frecuencias_anillo.csv"),
            "frecuencias_satisfaccion": _cargar_csv_como_lista(DIR_TABLAS / "tabla_03_frecuencias_satisfaccion.csv"),
            "frecuencias_trafico": _cargar_csv_como_lista(DIR_TABLAS / "tabla_04_frecuencias_trafico.csv"),
            "frecuencias_tiempo_sturges": _cargar_csv_como_lista(DIR_TABLAS / "tabla_05_frecuencias_tiempo_sturges.csv"),
            "frecuencias_gasto_sturges": _cargar_csv_como_lista(DIR_TABLAS / "tabla_06_frecuencias_gasto_sturges.csv"),
            "descriptiva_sin_agrupar": _cargar_csv_como_lista(DIR_TABLAS / "tabla_07_resumen_descriptivo_sin_agrupar.csv"),
            "descriptiva_agrupada": _cargar_csv_como_lista(DIR_TABLAS / "tabla_08_resumen_descriptivo_agrupado.csv"),
            "contingencia_medio_vs_tarde": _cargar_csv_como_lista(DIR_TABLAS / "tabla_09_contingencia_medio_vs_tarde.csv"),
            "contingencia_trafico_vs_tarde": _cargar_csv_como_lista(DIR_TABLAS / "tabla_10_contingencia_trafico_vs_tarde.csv"),
            "probabilidades_eventos": _cargar_csv_como_lista(DIR_TABLAS / "tabla_11_probabilidades_eventos.csv"),
            "regresion_anillo_vs_tiempo": _cargar_csv_como_lista(DIR_TABLAS / "tabla_12_regresion_anillo_vs_tiempo.csv"),
        },
    }

    RUTA_SALIDA.parent.mkdir(parents=True, exist_ok=True)
    RUTA_SALIDA.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Archivo generado correctamente: {RUTA_SALIDA} ({len(registros)} registros)")


if __name__ == "__main__":
    main()
