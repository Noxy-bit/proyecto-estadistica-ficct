# Contexto Oficial para Devin — Entrega Final (`n = 31`)

> [!IMPORTANT]
> **REGLA ABSOLUTA — ÚNICA FUENTE DE VERDAD**
> La **ÚNICA fuente de verdad** para la entrega final es la carpeta `entrega_final_n31/` (corte real de encuesta con **`n = 31`** respuestas reales de Google Forms).
> Queda estrictamente **prohibido**:
> - Mezclar cifras, tablas, gráficos o conclusiones del borrador/referencia anterior (`n = 54`, ubicado en `data/`, `src/`, `scripts/`, `output/`, `docs/`, `web/`, `app.py`).
> - Inventar, completar por suposición o alterar respuestas de la encuesta.
> - Borrar o modificar la versión anterior (`n = 54`) o la configuración de Vercel (`vercel.json`, `.vercelignore`, `web/`).

---

## 1. Datos Institucionales

- **Universidad:** Universidad Autónoma Gabriel René Moreno (UAGRM)
- **Facultad:** Facultad de Ingeniería en Ciencias de la Computación y Telecomunicaciones (FICCT)
- **Asignatura:** Probabilidad y Estadística I (MAT 202)
- **Docente:** Ing. Diego Antequera Virhuez
- **Integrantes del grupo:**
  1. Saul Pedrazas Yepez — Registro: `226017885`
  2. Oscar Alejandro Nava Orihuela — Registro: `226037215`
  3. Matías Cesar Montaño Salamanca — Registro: `226037150`
  4. Fabricio Lupati Azurduy — Registro: `226111652`
- **Repositorio oficial:** `https://github.com/Noxy-bit/proyecto-estadistica-ficct`

---

## 2. Requisitos Oficiales del Docente

1. **Proyecto en R + Shiny (pizarra: 10–15 puntos extras):**
   - Implementación en **R** utilizando el paquete `stats` y una aplicación funcional en **Shiny** (`entrega_final_n31/r_shiny/proyecto_shiny.R`).
   - Carga dinámica del archivo **CSV** real de Google Forms (`entrega_final_n31/datos/encuesta_original_31.csv`) y código fuente completo disponible en el repositorio.
   - Uso de IA permitido siempre que el equipo comprenda y defienda los resultados, criterios estadísticos y código.
2. **Tarea obligatoria de 2 regresiones no lineales:**
   - **Regresión Logística Binaria** (`stats::glm(..., family = binomial(link = "logit"))`).
   - **Regresión Exponencial con error multiplicativo** (`stats::lm(log(gasto_bs) ~ tiempo10)` con retransformación mediante factor de smearing).
   - Para ambos modelos se debe documentar: **definición**, **ámbito de aplicación**, **ejemplo contextualizado con sus variables** (`X`, `Y`) e **interpretación** rigurosa (incluyendo limitaciones y carácter exploratorio).

---

## 3. Inventario de Archivos en `entrega_final_n31/`

```text
entrega_final_n31/
├── CONTEXTO_OFICIAL_DEVIN.md
├── assets/
│   ├── logo_ficct_blanco.png
│   ├── logo_ficct_negro.jpg
│   └── logo_uagrm_2.png
├── datos/
│   └── encuesta_original_31.csv
├── informe_base/
│   └── Informe_actualizado_Transporte_FICCT_APA7.pdf
├── r_shiny/
│   └── proyecto_shiny.R
└── salidas_verificadas/
    ├── graficos/
    │   ├── barras_satisfaccion.png
    │   ├── barras_tarde.png
    │   ├── barras_trafico.png
    │   ├── barras_transporte.png
    │   ├── cajas_gasto_bs.png
    │   ├── cajas_tiempo_min.png
    │   ├── diagnostico_exponencial.png
    │   ├── histograma_gasto_bs.png
    │   ├── histograma_tiempo_min.png
    │   ├── ojiva_gasto_bs.png
    │   ├── ojiva_tiempo_min.png
    │   ├── poligono_gasto_bs.png
    │   ├── poligono_tiempo_min.png
    │   ├── regresion_exponencial.png
    │   ├── regresion_logistica.png
    │   └── transporte_y_tardanza.png
    └── tablas/
        ├── 01_datos_preparados.csv
        ├── 02_registro_limpieza.csv
        ├── 03_pendientes_revision.csv
        ├── 04_medidas_estadisticas.csv
        ├── 05_transporte_y_tardanza.csv
        ├── 06_trafico_y_tardanza.csv
        ├── 07_probabilidades.csv
        ├── 08_comprobaciones_probabilidad.csv
        ├── 09_interpretacion_preliminar.txt
        ├── 10_explicacion_regresiones.txt
        ├── frecuencias_anillo.csv
        ├── frecuencias_dias.csv
        ├── frecuencias_genero.csv
        ├── frecuencias_ocupacion.csv
        ├── frecuencias_satisfaccion.csv
        ├── frecuencias_tarde.csv
        ├── frecuencias_trafico.csv
        ├── frecuencias_transporte.csv
        ├── intervalos_gasto_bs.csv
        ├── intervalos_tiempo_min.csv
        ├── regresion_exponencial_coeficientes.csv
        ├── regresion_exponencial_curva.csv
        ├── regresion_exponencial_diagnostico.csv
        ├── regresion_logistica_ajuste_muestra.csv
        ├── regresion_logistica_coeficientes.csv
        ├── regresion_logistica_curva.csv
        └── regresiones_estado.csv
```

---

## 4. Resumen Numérico Verificado (`n = 31`)

Resultados reproducidos directamente desde `entrega_final_n31/r_shiny/proyecto_shiny.R` ejecutando `analizar_encuesta()` y `completar_analisis()` sobre `entrega_final_n31/datos/encuesta_original_31.csv`:

### 4.1 Calidad y Limpieza de Datos
- **Total de respuestas importadas:** `n = 31`
- **Valores faltantes en variables numéricas (`edad`, `dias`, `tiempo_min`, `gasto_bs`):** `0`
- **Observaciones pendientes de confirmar (`03_pendientes_revision.csv`):** `2` registros en `tiempo_min` (ID 2 = `2` min; ID 16 = `1` min; se conservan en minutos con estado `CONFIRMAR` para verificar si quisieron indicar horas).
- **Transformaciones de intervalos por punto medio (`02_registro_limpieza.csv`):**
  - ID 9 (`tiempo_min`): `"20-25"` → `22.5` (`APROXIMADO`)
  - ID 9 (`gasto_bs`): `"15-20"` → `17.5` (`APROXIMADO`)
  - ID 25 (`gasto_bs`): `"10-15bs"` → `12.5` (`APROXIMADO`) *(nota: este registro faltaba en Tabla 2 del borrador PDF y debe incluirse en el documento final)*

### 4.2 Medidas Descriptivas (`04_medidas_estadisticas.csv`)
| Variable | `n` válidos | Faltantes | Media | Mediana | Moda | DE (`n-1`) | Mín | Máx | Q1 | Q3 | RIC | CV (%) |
|---|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|
| `edad` | 31 | 0 | 19.42 | 19.00 | 18 | 1.96 | 17 | 26 | 18.0 | 20.0 | 2.0 | 10.11 |
| `dias` | 31 | 0 | 5.26 | 5.00 | 5 | 1.03 | 1 | 7 | 5.0 | 6.0 | 1.0 | 19.62 |
| `tiempo_min` | 31 | 0 | 43.15 | 45.00 | 60 | 30.66 | 1 | 120 | 17.5 | 60.0 | 42.5 | 71.07 |
| `gasto_bs` | 31 | 0 | 18.16 | 10.00 | 10 | 18.77 | 0 | 77 | 6.5 | 22.0 | 15.5 | 103.37 |

### 4.3 Probabilidades (`07_probabilidades.csv` y `08_comprobaciones_probabilidad.csv`)
- **$P(A)$ tardanza en el último mes (`Si`):** `22 / 31 = 0.7097` (**70.97%**)
- **$P(\neg A)$ sin tardanza (`No`):** `9 / 31 = 0.2903` (**29.03%**)
- **$P(B)$ transporte en micro o bus:** `28 / 31 = 0.9032` (**90.32%**)
- **$P(A \cap B)$ tardanza y micro/bus:** `21 / 31 = 0.6774` (**67.74%**)
- **$P(A \cup B)$ tardanza o micro/bus:** `29 / 31 = 0.9355` (**93.55%**)
- **$P(A \mid B)$ tardanza dado micro/bus (Bayes):** `21 / 28 = 0.7500` (**75.00%**)
- **$P(B \mid A)$ micro/bus dado tardanza:** `21 / 22 = 0.9545` (**95.45%**)

### 4.4 Regresión Logística Binaria (`n = 31`; `Si = 22`, `No = 9`)
- **Modelo:** $\text{logit}(p) = \beta_0 + \beta_1 \cdot \text{tiempo10}$, donde $\text{tiempo10} = \text{tiempo\_min} / 10$.
- **Intercepto ($\beta_0$):** `0.7649` (`EE = 0.6865`, `z = 1.114`, `p = 0.265`)
- **Pendiente ($\beta_1$):** `0.0303` (`EE = 0.1336`, `z = 0.227`, **`p = 0.821`**)
- **Razón de odds ($\exp(\beta_1)$):** `1.0308` por cada 10 minutos adicionales.
- **Probabilidad ajustada en la mediana (`45` min):** `71.12%`.
- **Estado:** Ajuste exploratorio (efecto no estadísticamente significativo en esta muestra).

### 4.5 Regresión Exponencial con Error Multiplicativo (`n = 30`; excluye `1` observación con `gasto_bs = 0`)
- **Modelo:** $\log(\text{gasto\_bs}) = a + b \cdot \text{tiempo10} + \varepsilon$
- **Intercepto ($a$):** `1.9050` (`EE = 0.2962`, `t = 6.431`, `p = 5.78e-07`)
- **Pendiente ($b$):** `0.1329` (`EE = 0.0554`, `t = 2.401`, `p = 0.0232`)
- **Cambio geométrico por 10 min adicionales:** `+14.22%` ($\exp(0.1329) - 1 = 0.142156$)
- **$R^2$ en escala logarítmica:** `0.1707` ($R^2$ ajustado: `0.1411`)
- **Factor de smearing de Duan:** `1.4428` (`mean(exp(residuals))`)
- **Estado:** Ajuste exploratorio; revisar gráficos de residuos (`diagnostico_exponencial.png`) antes de aceptar la forma exponencial.

---

## 5. Alcance de las Próximas Entregas para Devin

1. **Diapositivas web interactivas para exposición (~5 minutos):**
   - Construir una presentación web interactiva basada **exclusivamente** en los datos y salidas verificadas de `entrega_final_n31/` (`n = 31`).
   - Incluir gráficos dinámicos con los datos reales (`n = 31`), controles/sliders interactivos para explorar la regresión logística y la regresión exponencial, el logo FICCT en tema oscuro (`assets/logo_ficct_negro.jpg`), una transición limpia hacia la demostración en vivo de **RStudio / Shiny** (`r_shiny/proyecto_shiny.R`) y un bloque final preparado para incrustar o reproducir el video demo.

2. **Documento final APA 7 listo para empastar:**
   - Tomar como base `informe_base/Informe_actualizado_Transporte_FICCT_APA7.pdf` y generar la versión definitiva lista para impresión y empastado.
   - Aplicar márgenes APA 7 con margen adicional de encuadernación.
   - Diseñar portada institucional completa con los logos de **UAGRM** (`assets/logo_uagrm_2.png`) y **FICCT** (`assets/logo_ficct_blanco.png`).
   - Corregir la **Tabla 2** agregando explícitamente el registro **ID 25** (`gasto_bs`: `10-15bs` → `12.5 Bs`, `APROXIMADO`).
   - Eliminar cualquier nota de borrador interno o referencia a revisiones preliminares no destinadas al lector final.
   - Incorporar gráficos limpios en alta resolución correspondientes a `n = 31` y un **código QR del repositorio** (`https://github.com/Noxy-bit/proyecto-estadistica-ficct`) que incluya una imagen de gatito en el centro.

3. **Fase posterior — Cortometraje animado corto (45–60 s) de cierre:**
   - Pieza audiovisual breve (45–60 segundos) como cierre creativo del proyecto sobre el transporte estudiantil FICCT–UAGRM, alineada con las cifras reales (`n = 31`).
