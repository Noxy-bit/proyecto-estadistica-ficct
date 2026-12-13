# Análisis Estadístico del Transporte Estudiantil — FICCT (UAGRM)

> ### Entrega oficial vigente (`n = 31`) — Única fuente de verdad para la defensa final
> - **Carpeta oficial vigente:** [`entrega_final_n31/`](entrega_final_n31/) (corte real de encuesta con `n = 31` respuestas).
> - **Contexto y especificaciones para continuar el desarrollo:** [`entrega_final_n31/CONTEXTO_OFICIAL_DEVIN.md`](entrega_final_n31/CONTEXTO_OFICIAL_DEVIN.md)
> - **Aplicación R + Shiny oficial (`n = 31`):** [`entrega_final_n31/r_shiny/proyecto_shiny.R`](entrega_final_n31/r_shiny/proyecto_shiny.R)
> - **Dataset original oficial (`n = 31`):** [`entrega_final_n31/datos/encuesta_original_31.csv`](entrega_final_n31/datos/encuesta_original_31.csv)
> - **Salidas verificadas (`n = 31`):** [`entrega_final_n31/salidas_verificadas/`](entrega_final_n31/salidas_verificadas/)
> - **Informe base actualizado (`n = 31`):** [`entrega_final_n31/informe_base/Informe_actualizado_Transporte_FICCT_APA7.pdf`](entrega_final_n31/informe_base/Informe_actualizado_Transporte_FICCT_APA7.pdf)

---

> ### Referencia histórica v1 (`n = 54`) — Demo web Vercel y documentos previos
> Los archivos originales de la raíz (`web/`, `data/`, `src/`, `scripts/`, `output/`, `docs/`, `app.py`) corresponden a la **referencia v1 (`n = 54`)** y se mantienen intactos para preservar el despliegue estático en Vercel. **No deben mezclarse con los resultados de `entrega_final_n31/` (`n = 31`).**
> - **Página web interactiva en vivo (Vercel, referencia v1 `n = 54`):** [https://proyecto-estadistica-ficct.vercel.app](https://proyecto-estadistica-ficct.vercel.app)
> - **Documentos de referencia v1 (`n = 54`):**
>   1. [docs/Informe_Final_Transporte_FICCT_APA7.pdf](docs/Informe_Final_Transporte_FICCT_APA7.pdf) — Informe APA 7 (v1)
>   2. [docs/Guia_Defensa_4_Integrantes.pdf](docs/Guia_Defensa_4_Integrantes.pdf) — Guía de estudio y reparto de defensa (v1)
>   3. [docs/Codigo_Completo_Explicado.pdf](docs/Codigo_Completo_Explicado.pdf) — Documento de código explicado (v1)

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
├── web/
│   ├── index.html                      # Aplicación web estática responsiva (Plotly.js) para Vercel
│   └── data.json                       # Datos y tablas generados desde CSV y output/tablas/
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
│   ├── generar_doc_codigo.py           # Genera Codigo_Completo_Explicado.docx y .pdf
│   ├── exportar_guia_pdf.py            # Exporta Guia_Defensa_4_Integrantes.docx y .pdf
│   ├── generar_web_data.py             # Genera web/data.json para el despliegue estático
│   └── analisis.R                      # Análisis completo en R/RStudio (incluye inferencia)
├── output/
│   ├── tablas/                         # Tablas resumen listas para el informe
│   ├── figuras/                        # Gráficos PNG de 300 DPI (APA 7, Python)
│   ├── figuras_R/                      # Gráficos PNG generados con ggplot2 en R
│   └── resumen_R.txt                   # Resumen completo impreso por analisis.R
├── docs/
│   ├── Informe_Final_Transporte_FICCT_APA7.pdf   # Informe final en formato APA 7
│   ├── Informe_Final_Transporte_FICCT_APA7.docx  # Versión editable del informe
│   ├── Guia_Defensa_4_Integrantes.pdf            # Guía de defensa lista para celular/WhatsApp
│   ├── Guia_Defensa_4_Integrantes.docx           # Versión editable de la guía de defensa
│   ├── Codigo_Completo_Explicado.pdf             # Código completo explicado paso a paso
│   ├── Codigo_Completo_Explicado.docx            # Versión editable del código explicado
│   └── guia_defensa_4_integrantes.md             # Guía original en Markdown
├── app.py                              # Aplicación web interactiva en Streamlit
├── vercel.json                         # Configuración estática de Vercel (outputDirectory: web)
├── .vercelignore                       # Excluye Python/R/docs para que Vercel publique solo web/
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
