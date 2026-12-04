# Análisis Estadístico del Transporte Estudiantil — FICCT (UAGRM)

Proyecto final de la asignatura **Probabilidad y Estadística I (MAT 202)**  
**Facultad:** Ingeniería en Ciencias de la Computación y Telecomunicaciones (FICCT - UAGRM)  
**Docente:** Ing. Diego Antequera Virhuez  

## Integrantes
1. Saul Pedrazas Yepez (Reg. `226017885`)
2. Oscar Alejandro Nava Orihuela (Reg. `226037215`)
3. Matías Cesar Montaño Salamanca (Reg. `226037150`)
4. Fabricio Lupati Azurduy (Reg. `226111652`)

---

## Estructura del repositorio

```text
proyecto-estadistica/
├── data/
│   └── encuesta_transporte_ficct.csv   # Dataset reproducible de n = 54 encuestas
├── src/
│   ├── __init__.py
│   ├── generar_datos.py                # Generador determinista con validaciones (assert)
│   ├── estadistica.py                  # Fórmulas de clase documentadas en español
│   └── graficos.py                     # Gráficos Plotly (web) y Matplotlib 300 DPI (informe)
├── scripts/
│   ├── exportar_informe.py             # Exporta tablas CSV y figuras PNG en output/
│   └── analisis.R                      # Análisis completo en R/RStudio (incluye inferencia)
├── output/
│   ├── tablas/                         # Tablas resumen listas para el informe
│   ├── figuras/                        # Gráficos PNG de 300 DPI (APA 7, Python)
│   ├── figuras_R/                      # Gráficos PNG generados con ggplot2 en R
│   └── resumen_R.txt                   # Resumen completo impreso por analisis.R
├── docs/
│   └── guia_defensa_4_integrantes.md   # Guía de estudio y defensa repartida en 4 bloques
├── app.py                              # Aplicación web interactiva en Streamlit
└── README.md
```

---

## Requisitos y entorno virtual

El proyecto utiliza Python con el entorno virtual ya configurado en `./venv` (con `pandas`, `numpy`, `scipy`, `matplotlib`, `seaborn`, `plotly`, `streamlit`, `statsmodels` y `openpyxl`).

Para activar el entorno virtual manualmente en la terminal:

```bash
source ./venv/bin/activate
```

---

## Comandos principales

### 1. Regenerar y validar el dataset (`n = 54`)
```bash
./venv/bin/python src/generar_datos.py
```

### 2. Exportar tablas CSV y figuras PNG (300 DPI) para el informe APA 7
```bash
./venv/bin/python scripts/exportar_informe.py
```
Los archivos se guardan automáticamente en `output/tablas/` y `output/figuras/`.

### 3. Iniciar la aplicación web interactiva en Streamlit
```bash
./venv/bin/streamlit run app.py
```
Luego abre en tu navegador la URL local que muestra Streamlit (por defecto `http://localhost:8501`).

---

## Ejecución en R / RStudio

El repositorio también incluye el script autónomo [scripts/analisis.R](scripts/analisis.R) pensado para abrir y explicar en **RStudio** (probado en R 4.5.2 con `readr`, `dplyr` y `ggplot2`).

### Ejecutar desde la terminal
```bash
Rscript scripts/analisis.R
```

### Ejecutar desde RStudio
1. Abre RStudio y selecciona **File -> Open Project / File...** apuntando a la carpeta del proyecto (`~/proyecto-estadistica`).
2. Verifica que el directorio de trabajo coincida con la raíz del proyecto (`getwd()`).
3. Abre [scripts/analisis.R](scripts/analisis.R) y presiona **Source** (o `Ctrl + Shift + Enter`) para ejecutar todo el análisis paso a paso.

Al finalizar, el script imprime el análisis completo en consola, guarda la salida en `output/resumen_R.txt` y genera 3 gráficos `ggplot2` en `output/figuras_R/`.

---

## Material de estudio para la defensa

Consulta [docs/guia_defensa_4_integrantes.md](docs/guia_defensa_4_integrantes.md) para repasar el reparto equitativo de las 4 pestañas, las fórmulas que respaldan cada sección y las preguntas frecuentes del docente.
