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
│   ├── generar_documento.py            # Genera el informe APA 7 en DOCX
│   └── analisis.R                      # Análisis completo en R/RStudio (incluye inferencia)
├── output/
│   ├── tablas/                         # Tablas resumen listas para el informe
│   ├── figuras/                        # Gráficos PNG de 300 DPI (APA 7, Python)
│   ├── figuras_R/                      # Gráficos PNG generados con ggplot2 en R
│   └── resumen_R.txt                   # Resumen completo impreso por analisis.R
├── docs/
│   ├── Informe_Final_Transporte_FICCT_APA7.pdf   # Informe final en formato APA 7
│   ├── Informe_Final_Transporte_FICCT_APA7.docx  # Versión editable del informe
│   └── guia_defensa_4_integrantes.md             # Guía de estudio y defensa en 4 bloques
├── app.py                              # Aplicación web interactiva en Streamlit
├── requirements.txt
└── README.md
```

---

## Informe Final (APA 7)

El documento final completo del proyecto (carátula, marco teórico, tabulación, descriptiva, bidimensional, regresión, inferencia, conclusiones y anexos) está disponible listo para leer o imprimir en:

- [docs/Informe_Final_Transporte_FICCT_APA7.pdf](docs/Informe_Final_Transporte_FICCT_APA7.pdf)
- Versión editable: [docs/Informe_Final_Transporte_FICCT_APA7.docx](docs/Informe_Final_Transporte_FICCT_APA7.docx)

---

## Ejecución en R / RStudio

El análisis estadístico completo (tablas de frecuencia, Sturges, descriptiva, contingencia, Bayes, mínimos cuadrados, distribuciones Binomial/Poisson/Normal, prueba Shapiro-Wilk, intervalos de confianza al 95% y tamaño de muestra) corre de forma autónoma en R mediante [scripts/analisis.R](scripts/analisis.R) (probado en R 4.5.2 con `readr`, `dplyr` y `ggplot2`).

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

## Ejecución en Python y Streamlit

### Requisitos y entorno virtual

El proyecto utiliza Python con las librerías listadas en `requirements.txt` (`pandas`, `numpy`, `scipy`, `matplotlib`, `seaborn`, `plotly`, `streamlit`, `statsmodels`, `openpyxl` y `python-docx`).

Para activar el entorno virtual ya creado localmente en la terminal:

```bash
source ./venv/bin/activate
```

### 1. Regenerar y validar el dataset (`n = 54`)
```bash
./venv/bin/python src/generar_datos.py
```

### 2. Exportar tablas CSV y figuras PNG (300 DPI)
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

## Material de estudio para la defensa

Consulta [docs/guia_defensa_4_integrantes.md](docs/guia_defensa_4_integrantes.md) para repasar el reparto equitativo de las 4 pestañas, las fórmulas que respaldan cada sección y las preguntas frecuentes del docente.
