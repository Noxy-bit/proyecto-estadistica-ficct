# Guía de Estudio y Defensa — Proyecto Final MAT 202

**Título del proyecto:** Análisis Estadístico del Tiempo de Traslado, Gasto Semanal y Satisfacción en el Transporte de los Estudiantes de la FICCT - UAGRM  
**Docente:** Ing. Diego Antequera Virhuez  
**Muestra:** $n = 54$ estudiantes encuestados  

En esta guía organizamos nuestra exposición en cuatro bloques equilibrados, uno por cada pestaña de la aplicación web. Redactamos siempre en primera persona del plural ("nosotros") porque todo el análisis fue diseñado y validado en equipo.

---

## Reparto de Integrantes y Pestañas

| Integrante | Registro | Pestaña asignada | Tema central |
| :--- | :--- | :--- | :--- |
| **Saul Pedrazas Yepez** | `226017885` | Pestaña 1 | Datos, muestra y Tablas de Frecuencia (Sturges) |
| **Oscar Alejandro Nava Orihuela** | `226037215` | Pestaña 2 | Descriptiva, Posición ($Q_k$), Dispersión ($CV$) y Forma ($As_2$) |
| **Matías Cesar Montaño Salamanca** | `226037150` | Pestaña 3 | Estadística Bidimensional, Probabilidades y Bayes |
| **Fabricio Lupati Azurduy** | `226111652` | Pestaña 4 | Correlación ($r$), Regresión Lineal Simple y Pronóstico |

---

## Integrante 1: Saul Pedrazas Yepez — Pestaña 1 ("Datos y Tablas de Frecuencia")

### Qué presentamos
1. Explicamos el contexto de nuestra encuesta ($n = 54$ estudiantes de la FICCT) y los 4 indicadores principales: tamaño de muestra, tiempo medio de ida ($\approx 50.70\text{ min}$), gasto semanal mediano ($18.0\text{ Bs}$) y porcentaje de llegadas tarde ($77.8\%$).
2. Mostramos las tablas de frecuencias para variables cualitativas y discretas (género, anillo de residencia, medio de transporte, satisfacción y tráfico) y cómo nuestra aplicación permite también subir cualquier archivo `.csv` externo.
3. Explicamos cómo construimos la tabla de frecuencias agrupadas para el tiempo de traslado usando la **Regla de Sturges**.

### Fórmulas que respaldan esta parte
- Frecuencia relativa: $fr_i = \frac{f_i}{n}$ y porcentaje: $\% = fr_i \cdot 100$.
- Regla de Sturges para el número de intervalos:
  $$k = 1 + 3.322 \cdot \log_{10}(n) \implies k = 1 + 3.322 \cdot \log_{10}(54) \approx 6.76 \approx 7\text{ clases}$$
- Rango y amplitud: $R = x_{\max} - x_{\min}$ y $C = \lceil R / k \rceil$.
- Marca de clase: $PM_i = \frac{L_i + L_s}{2}$.

### 3 posibles preguntas del docente y respuestas cortas
1. **¿Por qué redondearon $k$ a 7 clases si la fórmula dio 6.76?**  
   *Respuesta:* Porque $k$ representa la cantidad de intervalos de clase y debe ser un entero positivo; al redondear $6.76$ al entero más cercano obtenemos $7$ intervalos limpios de amplitud $C = 10$ minutos para el tiempo de traslado.
2. **¿Cuál es la diferencia entre $f_i$ y $F_i$?**  
   *Respuesta:* $f_i$ es la frecuencia absoluta de cada clase (cuántos estudiantes caen en ese intervalo), mientras que $F_i$ es la frecuencia acumulada hasta esa clase ($\sum_{j=1}^{i} f_j$).
3. **¿Cómo clasifican el anillo 10 en la encuesta?**  
   *Respuesta:* En nuestro diseño, los valores 1 al 9 corresponden al anillo respectivo y el valor 10 representa a los 12 estudiantes que viven fuera de los anillos.

---

## Integrante 2: Oscar Alejandro Nava Orihuela — Pestaña 2 ("Descriptiva, Posición y Forma")

### Qué presentamos
1. Presentamos las medidas de tendencia central, posición, dispersión y forma para tiempo, gasto, edad y días de asistencia, comparando resultados sin agrupar y agrupados.
2. Activamos en vivo la casilla **"Excluir valores atípicos de gasto (120 y 200 Bs)"** para demostrar cómo dos casos extremos elevan la media ($\approx 25.78\text{ Bs}$) y disparan el $CV$, mientras la mediana se mantiene estable en $18\text{ Bs}$.
3. Explicamos paso a paso el cálculo de los cuartiles $Q_1, Q_2, Q_3$ y la asimetría $As_2$ de Pearson.

### Fórmulas que respaldan esta parte
- Media muestral: $\bar{x} = \frac{\sum x_i}{n}$ (sin agrupar) y $\bar{x} = \frac{\sum f_i \cdot PM_i}{n}$ (agrupada).
- Cuartiles agrupados:
  $$Q_k = L_i + \frac{\frac{k \cdot n}{4} - F_{i-1}}{f_i} \cdot C$$
- Varianza y desviación estándar muestral:
  $$S^2 = \frac{\sum (x_i - \bar{x})^2}{n - 1}, \quad S = \sqrt{S^2}$$
- Coeficiente de Variación: $CV = \frac{S}{\bar{x}} \cdot 100\%$ (baja $<20\%$, moderada $20\%\text{–}40\%$, alta $>40\%$).
- Segundo Coeficiente de Asimetría de Pearson: $As_2 = \frac{3(\bar{x} - Md)}{S}$.

### 3 posibles preguntas del docente y respuestas cortas
1. **¿Por qué usan $n - 1$ en el denominador de la varianza?**  
   *Respuesta:* Porque trabajamos con una muestra ($n = 54$) y no con toda la población de la FICCT; dividir entre $n - 1$ (corrección de Bessel) hace que $S^2$ sea un estimador insesgado.
2. **¿Por qué en el gasto semanal recomiendan la mediana y no la media?**  
   *Respuesta:* Porque tenemos dos valores atípicos reales (120 y 200 Bs) que sesgan fuertemente la cola derecha ($As_2 > 0$); la mediana ($18\text{ Bs}$) no se deja arrastrar por extremos y refleja mejor al estudiante típico.
3. **¿Qué nos indica el signo de $As_2$?**  
   *Respuesta:* Si $As_2 > 0$ la distribución es asimétrica positiva (media mayor que mediana, cola a la derecha); si $As_2 < 0$ es asimétrica negativa; y si es cercano a 0 es aproximadamente simétrica.

---

## Integrante 3: Matías Cesar Montaño Salamanca — Pestaña 3 ("Bidimensional y Probabilidades")

### Qué presentamos
1. Analizamos dos variables cualitativas de forma simultánea mediante tablas de contingencia con totales marginales: **Medio de transporte vs. Llegó tarde** y **Nivel de tráfico vs. Llegó tarde**.
2. Interpretamos en tarjetas los valores de probabilidad simple, complemento, intersección, unión y probabilidad condicional, apoyándonos en el mapa de calor.
3. Verificamos si los eventos son independientes y comprobamos el **Teorema de Bayes**.

### Fórmulas que respaldan esta parte
- Probabilidad clásica en muestra: $P(A) = \frac{n(A)}{n}$ y complemento $P(A^c) = 1 - P(A)$.
- Regla de la adición (unión): $P(A \cup B) = P(A) + P(B) - P(A \cap B)$.
- Probabilidad condicional: $P(A|B) = \frac{P(A \cap B)}{P(B)}$.
- Teorema de Bayes: $P(A|B) = \frac{P(B|A) \cdot P(A)}{P(B)}$.
- Condición de independencia: $P(A \cap B) = P(A) \cdot P(B)$.

### 3 posibles preguntas del docente y respuestas cortas
1. **¿Cuál es la diferencia entre $P(A \cap B)$ y $P(A|B)$?**  
   *Respuesta:* $P(A \cap B)$ divide entre el total de la muestra ($n = 54$), mientras que $P(A|B)$ restringe el espacio muestral únicamente a los casos donde ya ocurrió $B$ (divide entre $n(B)$).
2. **Según sus datos, ¿el tráfico alto influye en llegar tarde?**  
   *Respuesta:* Sí: entre los 46 estudiantes con tráfico Alto o Muy alto, 37 llegaron tarde ($37/46 \approx 80.4\%$), mientras que en tráfico Normal llegaron tarde 5 de 8 ($62.5\%$).
3. **¿Cómo comprueban si dos eventos son independientes en la tabla?**  
   *Respuesta:* Comparamos $P(A \cap B)$ contra el producto $P(A) \cdot P(B)$; si coinciden son independientes, y si difieren existe dependencia estadística.

---

## Integrante 4: Fabricio Lupati Azurduy — Pestaña 4 ("Correlación, Regresión y Pronóstico")

### Qué presentamos
1. Mostramos la relación cuantitativa entre dos variables: por defecto, $X =$ **Anillo de residencia** y $Y =$ **Tiempo de traslado de ida (minutos)**, aunque también podemos seleccionar cualquier otro par numérico.
2. Explicamos la nube de puntos (diagrama de dispersión), la covarianza $S_{xy}$, el coeficiente de correlación de Pearson $r$ y la recta de Mínimos Cuadrados $\hat{Y} = a + bX$.
3. Usamos el deslizador interactivo para pronosticar cuántos minutos tarda en promedio un estudiante según el anillo en el que vive.

### Fórmulas que respaldan esta parte
- Covarianza muestral: $S_{xy} = \frac{\sum (x_i - \bar{x})(y_i - \bar{y})}{n - 1}$.
- Coeficiente de Correlación de Pearson: $r = \frac{S_{xy}}{S_x \cdot S_y}$ (siempre entre $-1$ y $+1$).
- Mínimos Cuadrados Ordinarios:
  $$b = \frac{\sum (x_i - \bar{x})(y_i - \bar{y})}{\sum (x_i - \bar{x})^2}, \qquad a = \bar{y} - b \cdot \bar{x}$$
- Recta de regresión estimada: $\hat{Y} = a + bX$.

### 3 posibles preguntas del docente y respuestas cortas
1. **¿Qué significa el valor de la pendiente $b$ en el contexto del proyecto?**  
   *Respuesta:* Indica cuántos minutos adicionales, en promedio, aumenta el tiempo de traslado de ida por cada anillo adicional que el estudiante se aleja del centro.
2. **¿Por qué calculamos $r$ además de la covarianza $S_{xy}$?**  
   *Respuesta:* Porque $S_{xy}$ depende de las unidades (anillos $\times$ minutos) y solo indica el signo de la relación; al dividir entre $S_x \cdot S_y$ obtenemos $r$, que es adimensional y permite medir la intensidad entre $-1$ y $+1$.
3. **¿Qué limitación tiene usar el modelo para predecir fuera del rango observado?**  
   *Respuesta:* La regresión es válida dentro del dominio estudiado (anillos 1 a 10); extrapolar demasiado lejos de los datos observados puede generar predicciones poco confiables.
