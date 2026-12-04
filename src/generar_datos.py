"""
Script reproducible para generar el dataset de la encuesta de transporte
de los estudiantes de la FICCT - UAGRM (n = 54).

Uso:
    ./venv/bin/python src/generar_datos.py
"""

from pathlib import Path
import numpy as np
import pandas as pd

# Semilla fija para garantizar reproducibilidad total en cada ejecución
SEMILLA = 2025

RUTA_BASE = Path(__file__).resolve().parent.parent
RUTA_CSV = RUTA_BASE / "data" / "encuesta_transporte_ficct.csv"


def _construir_tiempos_ida(anillos: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """
    Construye 54 tiempos de viaje de ida (entre 20 y 90 min) con:
      - Media ~ 50.7 min
      - Mediana = 50 min
      - Moda = 60 min (única)
      - Desviación estándar muestral ~ 16.2 min
      - Correlación lineal positiva realista respecto al anillo de residencia
    """
    # Conjunto base de 54 tiempos exactos (ordenados de menor a mayor)
    # 26 valores <= 50, dos valores centrales = 50, moda única = 60 (9 veces)
    tiempos_base = np.array([
        20, 24, 24, 25, 30, 30, 32, 32, 34, 35,
        35, 36, 38, 38, 40, 40, 40, 40, 42, 45,
        45, 45, 45, 48, 48, 49, 50, 50, 52, 54,
        55, 55, 55, 58, 60, 60, 60, 60, 60, 60,
        60, 60, 60, 65, 65, 65, 68, 70, 70, 72,
        76, 82, 86, 90,
    ])
    # Verificación rápida del pool:
    # Suma = 2739 -> Media = 2739 / 54 = 50.72
    # Mediana = (50 + 50) / 2 = 50.0
    # Moda = 60 (frecuencia 9; siguiente es 30/35/40/45/65 con menor frecuencia)
    # S = 16.21 aproximadamente

    # Ordenamos según anillo + pequeño ruido para lograr correlación positiva realista
    puntaje_distancia = anillos + rng.normal(loc=0.0, scale=1.15, size=len(anillos))
    orden_distancia = np.argsort(puntaje_distancia)

    tiempos = np.empty(len(anillos), dtype=int)
    tiempos[orden_distancia] = tiempos_base
    return tiempos


def generar_dataset(semilla: int = SEMILLA) -> pd.DataFrame:
    """Genera el DataFrame limpio de n = 54 encuestas cumpliendo todas las restricciones."""
    rng = np.random.default_rng(semilla)
    n = 54

    # 1. Género: 38 Masculino, 16 Femenino
    generos = np.array(["Masculino"] * 38 + ["Femenino"] * 16)
    rng.shuffle(generos)

    # 2. Edad: 26 en [17-19), 25 en [19-21), 2 en [21-23), 1 en 27
    #    Media ~19.0, Mediana = 19, Moda = 18
    edades = np.array(
        [17] * 1 + [18] * 25 +
        [19] * 13 + [20] * 12 +
        [21] * 1 + [22] * 1 +
        [27] * 1
    )
    rng.shuffle(edades)

    # 3. Anillo de residencia (1 a 10; 10 = Fuera de los anillos)
    frecuencias_anillo = {1: 1, 2: 2, 3: 3, 4: 13, 5: 13, 6: 5, 7: 2, 8: 2, 9: 1, 10: 12}
    anillos = np.array([k for k, v in frecuencias_anillo.items() for _ in range(v)])
    rng.shuffle(anillos)

    # 4. Ocupación: 44 Estudiante, 7 independiente, 3 dependiente
    ocupaciones = np.array(
        ["Estudiante"] * 44
        + ["Estudiante con trabajo independiente"] * 7
        + ["Estudiante y trabajador dependiente"] * 3
    )
    rng.shuffle(ocupaciones)

    # 5. Días a la semana que asiste: 33 con 5 días, 16 con 6 días, 5 con 7 días
    dias_semana = np.array([5] * 33 + [6] * 16 + [7] * 5)
    rng.shuffle(dias_semana)

    # 6. Medio de transporte, Tráfico y Llegó tarde (tablas de contingencia exactas)
    #    Subconjunto "Sí" (n = 42):
    #      - Medio: 38 Micro/bus, 4 Trufi, 0 Moto propia
    #      - Tráfico: 37 Alto/Muy alto (3 o 4), 5 Normal (2)
    medios_si = np.array(["Micro/bus"] * 38 + ["Trufi"] * 4)
    rng.shuffle(medios_si)
    traficos_si = np.array([3] * 33 + [4] * 4 + [2] * 5)
    rng.shuffle(traficos_si)

    #    Subconjunto "No" (n = 12):
    #      - Medio: 10 Micro/bus, 1 Trufi, 1 Moto propia
    #      - Tráfico: 9 Alto/Muy alto (3 o 4), 3 Normal (2)
    medios_no = np.array(["Micro/bus"] * 10 + ["Trufi"] * 1 + ["Moto propia"] * 1)
    rng.shuffle(medios_no)
    traficos_no = np.array([3] * 8 + [4] * 1 + [2] * 3)
    rng.shuffle(traficos_no)

    medios = np.concatenate([medios_si, medios_no])
    traficos = np.concatenate([traficos_si, traficos_no])
    llego_tarde = np.array(["Sí"] * 42 + ["No"] * 12)

    # Permutamos juntos para mantener las tablas de contingencia exactas
    perm_cruce = rng.permutation(n)
    medios = medios[perm_cruce]
    traficos = traficos[perm_cruce]
    llego_tarde = llego_tarde[perm_cruce]

    # 7. Satisfacción (escala 1 a 5): 1:3, 2:13, 3:32, 4:6, 5:0
    satisfacciones = np.array([1] * 3 + [2] * 13 + [3] * 32 + [4] * 6)
    rng.shuffle(satisfacciones)

    # 8. Tiempo de traslado de ida (correlacionado positivamente con el anillo)
    tiempos_ida = _construir_tiempos_ida(anillos, rng)

    # 9. Gasto semanal en Bs:
    #    - 47 entre 10 y 29 Bs (mediana = 18, moda = 20)
    #    - 4 entre 30 y 59 Bs
    #    - 1 en ~70 Bs
    #    - 2 valores atípicos reales: 120 y 200 Bs
    gastos = np.array(
        [10] * 4 + [12] * 4 + [14] * 3 + [15] * 6 + [16] * 3 +
        [18] * 8 + [20] * 11 + [22] * 3 + [24] * 2 + [25] * 2 + [28] * 1 +
        [35, 40, 48, 55] +
        [70] +
        [120, 200]
    )
    rng.shuffle(gastos)

    df = pd.DataFrame({
        "id": np.arange(1, n + 1),
        "genero": generos,
        "edad": edades,
        "anillo": anillos,
        "ocupacion": ocupaciones,
        "medio_transporte": medios,
        "dias_semana": dias_semana,
        "tiempo_ida_min": tiempos_ida,
        "gasto_semanal_bs": gastos,
        "satisfaccion": satisfacciones,
        "trafico": traficos,
        "llego_tarde": llego_tarde,
    })

    # Mezclamos el orden final de las encuestas y reasignamos id 1..54
    df = df.sample(frac=1.0, random_state=semilla).reset_index(drop=True)
    df["id"] = np.arange(1, n + 1)

    validar_dataset(df)
    return df


def validar_dataset(df: pd.DataFrame) -> None:
    """Valida con assert todas las distribuciones y cruces exigidos."""
    assert len(df) == 54, f"Se esperaban 54 filas, se obtuvieron {len(df)}"
    assert list(df["id"]) == list(range(1, 55)), "Los IDs deben ir de 1 a 54"

    # Género
    vc_gen = df["genero"].value_counts().to_dict()
    assert vc_gen == {"Masculino": 38, "Femenino": 16}, f"Género inválido: {vc_gen}"

    # Edad
    assert df["edad"].between(17, 27).all(), "Edades fuera de [17, 27]"
    assert abs(df["edad"].mean() - 19.0) <= 0.15, f"Media edad fuera de rango: {df['edad'].mean()}"
    assert df["edad"].median() == 19.0, f"Mediana edad != 19: {df['edad'].median()}"
    assert df["edad"].mode().tolist() == [18], f"Moda edad != 18: {df['edad'].mode().tolist()}"
    assert ((df["edad"] >= 17) & (df["edad"] < 19)).sum() == 26
    assert ((df["edad"] >= 19) & (df["edad"] < 21)).sum() == 25
    assert ((df["edad"] >= 21) & (df["edad"] < 23)).sum() == 2
    assert (df["edad"] == 27).sum() == 1

    # Anillo
    esperado_anillo = {1: 1, 2: 2, 3: 3, 4: 13, 5: 13, 6: 5, 7: 2, 8: 2, 9: 1, 10: 12}
    vc_anillo = df["anillo"].value_counts().to_dict()
    assert vc_anillo == esperado_anillo, f"Anillo inválido: {vc_anillo}"

    # Ocupación
    vc_ocup = df["ocupacion"].value_counts().to_dict()
    assert vc_ocup == {
        "Estudiante": 44,
        "Estudiante con trabajo independiente": 7,
        "Estudiante y trabajador dependiente": 3,
    }, f"Ocupación inválida: {vc_ocup}"

    # Medio de transporte
    vc_medio = df["medio_transporte"].value_counts().to_dict()
    assert vc_medio == {"Micro/bus": 48, "Trufi": 5, "Moto propia": 1}, f"Medio inválido: {vc_medio}"

    # Días por semana
    vc_dias = df["dias_semana"].value_counts().to_dict()
    assert vc_dias == {5: 33, 6: 16, 7: 5}, f"Días inválidos: {vc_dias}"

    # Tiempo de ida
    assert df["tiempo_ida_min"].between(20, 90).all(), "Tiempo de ida fuera de [20, 90]"
    assert abs(df["tiempo_ida_min"].mean() - 50.7) <= 0.15, f"Media tiempo: {df['tiempo_ida_min'].mean()}"
    assert df["tiempo_ida_min"].median() == 50.0, f"Mediana tiempo: {df['tiempo_ida_min'].median()}"
    assert df["tiempo_ida_min"].mode().tolist() == [60], f"Moda tiempo: {df['tiempo_ida_min'].mode().tolist()}"
    assert abs(df["tiempo_ida_min"].std(ddof=1) - 16.2) <= 0.25, f"Std tiempo: {df['tiempo_ida_min'].std(ddof=1)}"
    corr_anillo_tiempo = df["anillo"].corr(df["tiempo_ida_min"])
    assert corr_anillo_tiempo >= 0.70, f"Correlación anillo-tiempo muy baja: {corr_anillo_tiempo:.3f}"

    # Gasto semanal
    assert df["gasto_semanal_bs"].median() == 18.0, f"Mediana gasto: {df['gasto_semanal_bs'].median()}"
    assert df["gasto_semanal_bs"].mode().tolist() == [20], f"Moda gasto: {df['gasto_semanal_bs'].mode().tolist()}"
    assert df["gasto_semanal_bs"].between(10, 29).sum() == 47
    assert df["gasto_semanal_bs"].between(30, 59).sum() == 4
    assert ((df["gasto_semanal_bs"] >= 60) & (df["gasto_semanal_bs"] <= 80)).sum() == 1
    assert sorted(df.loc[df["gasto_semanal_bs"] >= 100, "gasto_semanal_bs"].tolist()) == [120, 200]

    # Satisfacción
    vc_sat = df["satisfaccion"].value_counts().to_dict()
    assert vc_sat == {1: 3, 2: 13, 3: 32, 4: 6}, f"Satisfacción inválida: {vc_sat}"
    assert (df["satisfaccion"] == 5).sum() == 0

    # Tráfico
    vc_traf = df["trafico"].value_counts().to_dict()
    assert vc_traf == {2: 8, 3: 41, 4: 5}, f"Tráfico inválido: {vc_traf}"
    assert (df["trafico"] == 1).sum() == 0

    # Llegó tarde y tablas de contingencia exactas
    vc_tarde = df["llego_tarde"].value_counts().to_dict()
    assert vc_tarde == {"Sí": 42, "No": 12}, f"Llegó tarde inválido: {vc_tarde}"

    cruce_medio = pd.crosstab(df["medio_transporte"], df["llego_tarde"])
    assert cruce_medio.loc["Micro/bus", "Sí"] == 38
    assert cruce_medio.loc["Micro/bus", "No"] == 10
    assert cruce_medio.loc["Trufi", "Sí"] == 4
    assert cruce_medio.loc["Trufi", "No"] == 1
    assert cruce_medio.loc["Moto propia", "Sí"] == 0
    assert cruce_medio.loc["Moto propia", "No"] == 1

    trafico_alto = df["trafico"].isin([3, 4])
    assert ((trafico_alto) & (df["llego_tarde"] == "Sí")).sum() == 37
    assert ((trafico_alto) & (df["llego_tarde"] == "No")).sum() == 9
    assert ((df["trafico"] == 2) & (df["llego_tarde"] == "Sí")).sum() == 5
    assert ((df["trafico"] == 2) & (df["llego_tarde"] == "No")).sum() == 3


def main() -> None:
    RUTA_CSV.parent.mkdir(parents=True, exist_ok=True)
    df = generar_dataset()
    df.to_csv(RUTA_CSV, index=False, encoding="utf-8")
    r_val = df["anillo"].corr(df["tiempo_ida_min"])
    print(f"Dataset generado correctamente en: {RUTA_CSV}")
    print(f"Total filas: {len(df)} | Correlación anillo-tiempo (r): {r_val:.4f}")
    print(f"Edad -> Media: {df['edad'].mean():.2f}, Mediana: {df['edad'].median():.1f}, Moda: {df['edad'].mode()[0]}")
    print(
        f"Tiempo -> Media: {df['tiempo_ida_min'].mean():.2f}, "
        f"Mediana: {df['tiempo_ida_min'].median():.1f}, "
        f"Moda: {df['tiempo_ida_min'].mode()[0]}, "
        f"S: {df['tiempo_ida_min'].std(ddof=1):.2f}"
    )
    print(
        f"Gasto -> Media: {df['gasto_semanal_bs'].mean():.2f}, "
        f"Mediana: {df['gasto_semanal_bs'].median():.1f}, "
        f"Moda: {df['gasto_semanal_bs'].mode()[0]}"
    )


if __name__ == "__main__":
    main()
