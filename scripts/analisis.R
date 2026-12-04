# ==============================================================================
# Análisis Estadístico del Transporte Estudiantil — FICCT (UAGRM)
# Asignatura: Probabilidad y Estadística I (MAT 202)
# Docente: Ing. Diego Antequera Virhuez
#
# Integrantes:
#   1. Saul Pedrazas Yepez (Reg. 226017885)
#   2. Oscar Alejandro Nava Orihuela (Reg. 226037215)
#   3. Matías Cesar Montaño Salamanca (Reg. 226037150)
#   4. Fabricio Lupati Azurduy (Reg. 226111652)
#
# Uso en terminal:
#   Rscript scripts/analisis.R
# Uso en RStudio:
#   Abrir el archivo y presionar "Source" (Ctrl + Shift + Enter)
# ==============================================================================

# Cargamos únicamente las librerías instaladas que utilizamos en el análisis
suppressPackageStartupMessages({
  library(readr)
  library(dplyr)
  library(ggplot2)
})

# Detectamos la ruta del proyecto para que funcione desde la raíz o desde scripts/
ruta_csv <- "data/encuesta_transporte_ficct.csv"
ruta_base <- "."
if (!file.exists(ruta_csv) && file.exists("../data/encuesta_transporte_ficct.csv")) {
  ruta_base <- ".."
  ruta_csv <- "../data/encuesta_transporte_ficct.csv"
}

ruta_salida_txt <- file.path(ruta_base, "output", "resumen_R.txt")
dir_figuras_r <- file.path(ruta_base, "output", "figuras_R")
dir.create(dirname(ruta_salida_txt), recursive = TRUE, showWarnings = FALSE)
dir.create(dir_figuras_r, recursive = TRUE, showWarnings = FALSE)

# Redirigimos la salida tanto a consola como al archivo output/resumen_R.txt
sink(ruta_salida_txt, split = TRUE)
on.exit({
  while (sink.number() > 0) sink()
}, add = TRUE)

cat("==============================================================================\n")
cat("ANÁLISIS ESTADÍSTICO EN R — TRANSPORTE ESTUDIANTIL FICCT (UAGRM) | MAT 202\n")
cat("==============================================================================\n\n")

# Leemos el dataset limpio generado previamente (n = 54)
datos <- read_csv(ruta_csv, show_col_types = FALSE)
n <- nrow(datos)
cat("Muestra cargada correctamente. Total de encuestas (n):", n, "\n")
cat("Total de variables:", ncol(datos), "\n\n")

# ------------------------------------------------------------------------------
# FUNCIONES AUXILIARES (MISMAS FÓRMULAS QUE VEMOS EN CLASE)
# ------------------------------------------------------------------------------

# Tabla de frecuencias para variables cualitativas o discretas
tabla_cualitativa <- function(vector, nombre_var) {
  conteo <- table(vector)
  f <- as.integer(conteo)
  n_tot <- sum(f)
  fr <- f / n_tot
  pct <- fr * 100
  F_acum <- cumsum(f)
  F_pct <- (F_acum / n_tot) * 100

  res <- data.frame(
    Categoria = names(conteo),
    f = f,
    fr = round(fr, 4),
    Porcentaje = round(pct, 2),
    F_acum = F_acum,
    F_pct = round(F_pct, 2),
    stringsAsFactors = FALSE
  )
  colnames(res)[1] <- nombre_var
  return(res)
}

# Tabla de frecuencias agrupadas con Regla de Sturges: k = 1 + 3.322 * log10(n)
tabla_sturges <- function(x) {
  x <- x[!is.na(x)]
  n_x <- length(x)
  x_min <- min(x)
  x_max <- max(x)
  rango <- x_max - x_min
  k_exacto <- 1 + 3.322 * log10(n_x)
  k <- max(1, round(k_exacto))

  es_entero <- all(abs(x - round(x)) < 1e-6)
  if (rango == 0) {
    C <- 1
    k <- 1
  } else if (es_entero && rango >= k) {
    C <- ceiling(rango / k)
  } else {
    C <- rango / k
  }

  filas <- vector("list", k)
  li <- x_min
  f_acum <- 0

  for (i in seq_len(k)) {
    ls <- li + C
    if (i == k) {
      ls_efectivo <- max(ls, x_max)
      fi <- sum(x >= li & x <= ls_efectivo + 1e-9)
      intervalo <- sprintf("[%g - %g]", li, ls_efectivo)
      ls_mostrar <- ls_efectivo
    } else {
      fi <- sum(x >= li & x < ls)
      intervalo <- sprintf("[%g - %g)", li, ls)
      ls_mostrar <- ls
    }
    f_acum <- f_acum + fi
    hi <- fi / n_x
    Hi <- f_acum / n_x
    pm <- (li + ls_mostrar) / 2

    filas[[i]] <- data.frame(
      Intervalo = intervalo,
      Li = li,
      Ls = ls_mostrar,
      PM = pm,
      fi = fi,
      Fi = f_acum,
      hi = round(hi, 4),
      Hi = round(Hi, 4),
      Porcentaje = round(hi * 100, 2),
      F_pct = round(Hi * 100, 2),
      stringsAsFactors = FALSE
    )
    li <- ls
  }

  tabla <- do.call(rbind, filas)
  list(
    tabla = tabla,
    n = n_x,
    k_exacto = k_exacto,
    k = k,
    rango = rango,
    C = C
  )
}

# Cálculo de la moda muestral
calcular_moda <- function(x) {
  x <- x[!is.na(x)]
  tab <- table(x)
  max_f <- max(tab)
  if (max_f == 1 && length(tab) > 1) {
    return("Sin moda")
  }
  modas <- names(tab)[tab == max_f]
  paste(modas, collapse = ", ")
}

# Resumen completo de medidas descriptivas sin agrupar
resumen_descriptivo <- function(x, nombre) {
  x <- x[!is.na(x)]
  n_x <- length(x)
  media <- mean(x)
  mediana <- median(x)
  moda <- calcular_moda(x)
  cuartiles <- as.numeric(quantile(x, probs = c(0.25, 0.50, 0.75), type = 7))
  d9 <- as.numeric(quantile(x, probs = 0.90, type = 7))
  varianza <- var(x)     # En R, var() divide entre (n - 1)
  desv_est <- sd(x)      # En R, sd() usa raíz de var() con (n - 1)
  cv <- (desv_est / media) * 100
  as2 <- 3 * (media - mediana) / desv_est

  data.frame(
    Variable = nombre,
    n = n_x,
    Media = round(media, 4),
    Mediana = round(mediana, 4),
    Moda = moda,
    Q1 = round(cuartiles[1], 4),
    Q2 = round(cuartiles[2], 4),
    Q3 = round(cuartiles[3], 4),
    D9 = round(d9, 4),
    Varianza_S2 = round(varianza, 4),
    Desv_Est_S = round(desv_est, 4),
    CV_pct = round(cv, 2),
    As2_Pearson = round(as2, 4),
    stringsAsFactors = FALSE
  )
}

# ==============================================================================
# A) TABLAS DE FRECUENCIA CUALITATIVAS Y AGRUPADAS (STURGES)
# ==============================================================================
cat("------------------------------------------------------------------------------\n")
cat("A) TABLAS DE FRECUENCIA CUALITATIVAS Y AGRUPADAS (REGLA DE STURGES)\n")
cat("------------------------------------------------------------------------------\n\n")

cat("1. Género:\n")
print(tabla_cualitativa(datos$genero, "Genero"), row.names = FALSE)

cat("\n2. Anillo de residencia (10 = Fuera de los anillos):\n")
print(tabla_cualitativa(factor(datos$anillo, levels = 1:10), "Anillo"), row.names = FALSE)

cat("\n3. Ocupación:\n")
print(tabla_cualitativa(datos$ocupacion, "Ocupacion"), row.names = FALSE)

cat("\n4. Medio de transporte:\n")
print(tabla_cualitativa(datos$medio_transporte, "Medio"), row.names = FALSE)

cat("\n5. Días de asistencia por semana:\n")
print(tabla_cualitativa(datos$dias_semana, "Dias"), row.names = FALSE)

cat("\n6. Nivel de satisfacción (1 a 5):\n")
print(tabla_cualitativa(factor(datos$satisfaccion, levels = 1:5), "Satisfaccion"), row.names = FALSE)

cat("\n7. Percepción del tráfico (1 a 4):\n")
print(tabla_cualitativa(factor(datos$trafico, levels = 1:4), "Trafico"), row.names = FALSE)

cat("\n8. ¿Llegó tarde por el transporte?:\n")
print(tabla_cualitativa(datos$llego_tarde, "Llego_tarde"), row.names = FALSE)

cat("\n9. Tiempo de traslado de ida (min) — Tabla agrupada (Regla de Sturges):\n")
st_tiempo <- tabla_sturges(datos$tiempo_ida_min)
cat(sprintf("   k exacto = %.4f -> k = %d | Rango = %.2f | Amplitud C = %.2f\n",
            st_tiempo$k_exacto, st_tiempo$k, st_tiempo$rango, st_tiempo$C))
print(st_tiempo$tabla, row.names = FALSE)

cat("\n10. Gasto semanal (Bs) — Tabla agrupada (Regla de Sturges):\n")
st_gasto <- tabla_sturges(datos$gasto_semanal_bs)
cat(sprintf("   k exacto = %.4f -> k = %d | Rango = %.2f | Amplitud C = %.2f\n",
            st_gasto$k_exacto, st_gasto$k, st_gasto$rango, st_gasto$C))
print(st_gasto$tabla, row.names = FALSE)

# ==============================================================================
# B) MEDIDAS DESCRIPTIVAS (INCLUYENDO GASTO CON Y SIN ATÍPICOS)
# ==============================================================================
cat("\n------------------------------------------------------------------------------\n")
cat("B) MEDIDAS DESCRIPTIVAS, POSICIÓN, DISPERSIÓN Y FORMA (As2 DE PEARSON)\n")
cat("------------------------------------------------------------------------------\n\n")

gasto_sin_atipicos <- datos$gasto_semanal_bs[!(datos$gasto_semanal_bs %in% c(120, 200))]

tabla_desc <- rbind(
  resumen_descriptivo(datos$tiempo_ida_min, "Tiempo ida (min)"),
  resumen_descriptivo(datos$gasto_semanal_bs, "Gasto semanal (Bs) - Completo"),
  resumen_descriptivo(gasto_sin_atipicos, "Gasto semanal (Bs) - Sin atípicos"),
  resumen_descriptivo(datos$edad, "Edad (años)"),
  resumen_descriptivo(datos$dias_semana, "Días por semana")
)
print(tabla_desc, row.names = FALSE)

cat("\nComparación clave de valores atípicos en gasto (120 y 200 Bs):\n")
cat(sprintf(" - Con atípicos (n=54): Media = %.2f Bs | Mediana = %.1f Bs | S = %.2f Bs | CV = %.2f%%\n",
            mean(datos$gasto_semanal_bs), median(datos$gasto_semanal_bs),
            sd(datos$gasto_semanal_bs),
            sd(datos$gasto_semanal_bs) / mean(datos$gasto_semanal_bs) * 100))
cat(sprintf(" - Sin atípicos (n=%d): Media = %.2f Bs | Mediana = %.1f Bs | S = %.2f Bs | CV = %.2f%%\n",
            length(gasto_sin_atipicos), mean(gasto_sin_atipicos), median(gasto_sin_atipicos),
            sd(gasto_sin_atipicos),
            sd(gasto_sin_atipicos) / mean(gasto_sin_atipicos) * 100))

# ==============================================================================
# C) TABLAS BIDIMENSIONALES, PROBABILIDADES Y TEOREMA DE BAYES
# ==============================================================================
cat("\n------------------------------------------------------------------------------\n")
cat("C) ESTADÍSTICA BIDIMENSIONAL, PROBABILIDADES Y TEOREMA DE BAYES\n")
cat("------------------------------------------------------------------------------\n\n")

analizar_cruce <- function(vec_a, vec_b, nombre_a, nombre_b, etiqueta_evento_a, cond_a, etiqueta_evento_b, cond_b) {
  tab <- table(vec_a, vec_b)
  names(dimnames(tab)) <- c(nombre_a, nombre_b)
  cat(sprintf("Tabla de contingencia (%s vs. %s) con marginales:\n", nombre_a, nombre_b))
  print(addmargins(tab))

  cat("\nFrecuencias condicionadas por fila (P(Columna | Fila)):\n")
  print(round(prop.table(tab, margin = 1), 4))

  cat("\nFrecuencias condicionadas por columna (P(Fila | Columna)):\n")
  print(round(prop.table(tab, margin = 2), 4))

  n_tot <- length(vec_a)
  n_a <- sum(cond_a)
  n_b <- sum(cond_b)
  n_inter <- sum(cond_a & cond_b)
  n_union <- sum(cond_a | cond_b)

  p_a <- n_a / n_tot
  p_b <- n_b / n_tot
  p_inter <- n_inter / n_tot
  p_union <- p_a + p_b - p_inter
  p_a_dado_b <- p_inter / p_b
  p_b_dado_a <- p_inter / p_a
  p_bayes <- (p_b_dado_a * p_a) / p_b
  dif_indep <- abs(p_inter - p_a * p_b)

  cat(sprintf("\nEventos analizados -> A: %s | B: %s\n", etiqueta_evento_a, etiqueta_evento_b))
  cat(sprintf("  P(A)      = %d/%d = %.4f | P(A^c) = %.4f\n", n_a, n_tot, p_a, 1 - p_a))
  cat(sprintf("  P(B)      = %d/%d = %.4f | P(B^c) = %.4f\n", n_b, n_tot, p_b, 1 - p_b))
  cat(sprintf("  P(A ∩ B)  = %d/%d = %.4f\n", n_inter, n_tot, p_inter))
  cat(sprintf("  P(A ∪ B)  = %d/%d = %.4f\n", n_union, n_tot, p_union))
  cat(sprintf("  P(A | B)  = %d/%d = %.4f\n", n_inter, n_b, p_a_dado_b))
  cat(sprintf("  P(B | A)  = %d/%d = %.4f\n", n_inter, n_a, p_b_dado_a))
  cat(sprintf("  Bayes     -> [P(B|A)*P(A)] / P(B) = %.4f (coincide con P(A|B) = %.4f)\n", p_bayes, p_a_dado_b))
  cat(sprintf("  Indep.    -> P(A)*P(B) = %.4f vs P(A∩B) = %.4f (dif = %.4f)\n\n",
              p_a * p_b, p_inter, dif_indep))
}

analizar_cruce(
  datos$medio_transporte, datos$llego_tarde,
  "Medio de transporte", "¿Llegó tarde?",
  "Usa Micro/bus", datos$medio_transporte == "Micro/bus",
  "Llegó tarde (Sí)", datos$llego_tarde == "Sí"
)

trafico_grupo <- ifelse(datos$trafico %in% c(3, 4), "Alto / Muy alto (3-4)", "Normal (2)")
analizar_cruce(
  trafico_grupo, datos$llego_tarde,
  "Percepción del tráfico", "¿Llegó tarde?",
  "Tráfico Alto/Muy alto", datos$trafico %in% c(3, 4),
  "Llegó tarde (Sí)", datos$llego_tarde == "Sí"
)

# ==============================================================================
# D) CORRELACIÓN, TABLA AUXILIAR Y REGRESIÓN LINEAL SIMPLE
# ==============================================================================
cat("------------------------------------------------------------------------------\n")
cat("D) CORRELACIÓN Y REGRESIÓN LINEAL SIMPLE (X = anillo, Y = tiempo_ida_min)\n")
cat("------------------------------------------------------------------------------\n\n")

X <- datos$anillo
Y <- datos$tiempo_ida_min
x_bar <- mean(X)
y_bar <- mean(Y)

tabla_aux <- data.frame(
  id = datos$id,
  X = X,
  Y = Y,
  X_menos_Xbar = round(X - x_bar, 4),
  Y_menos_Ybar = round(Y - y_bar, 4),
  Prod_desv = round((X - x_bar) * (Y - y_bar), 4),
  X_menos_Xbar_2 = round((X - x_bar)^2, 4),
  Y_menos_Ybar_2 = round((Y - y_bar)^2, 4)
)

cat("Tabla auxiliar de cálculo (primeras 10 filas como vista previa + sumatorias totales):\n")
print(head(tabla_aux, 10), row.names = FALSE)

sum_x <- sum(X)
sum_y <- sum(Y)
sum_prod <- sum((X - x_bar) * (Y - y_bar))
sum_dx2 <- sum((X - x_bar)^2)
sum_dy2 <- sum((Y - y_bar)^2)

cat("\nSumatorias totales de la tabla auxiliar (n = 54):\n")
cat(sprintf("  ΣX = %.2f (X̄ = %.4f) | ΣY = %.2f (Ȳ = %.4f)\n", sum_x, x_bar, sum_y, y_bar))
cat(sprintf("  Σ(X - X̄)(Y - Ȳ) = %.4f\n", sum_prod))
cat(sprintf("  Σ(X - X̄)²       = %.4f\n", sum_dx2))
cat(sprintf("  Σ(Y - Ȳ)²       = %.4f\n", sum_dy2))

sxy <- sum_prod / (n - 1)
sx <- sd(X)
sy <- sd(Y)
r_pearson <- sxy / (sx * sy)
b_pendiente <- sum_prod / sum_dx2
a_intercepto <- y_bar - b_pendiente * x_bar

# Verificación con la función nativa lm() de R
modelo_lm <- lm(tiempo_ida_min ~ anillo, data = datos)

cat("\nResultados del modelo de Mínimos Cuadrados:\n")
cat(sprintf("  Covarianza muestral (Sxy) = %.4f\n", sxy))
cat(sprintf("  Correlación de Pearson (r)= %.4f (R² = %.2f%%)\n", r_pearson, (r_pearson^2) * 100))
cat(sprintf("  Pendiente (b)             = %.4f (lm: %.4f)\n", b_pendiente, coef(modelo_lm)[2]))
cat(sprintf("  Intercepto (a)            = %.4f (lm: %.4f)\n", a_intercepto, coef(modelo_lm)[1]))
cat(sprintf("  Ecuación estimada         : Ŷ = %.4f + %.4f * X\n", a_intercepto, b_pendiente))

cat("\nPronósticos solicitados:\n")
for (an in c(4, 5, 10)) {
  y_hat <- a_intercepto + b_pendiente * an
  etiqueta_an <- ifelse(an == 10, "10 (Fuera de los anillos)", paste0(an, ".º anillo"))
  cat(sprintf("  - Para %s (X = %d): tiempo estimado = %.2f min\n", etiqueta_an, an, y_hat))
}

# ==============================================================================
# E) MODELOS DE DISTRIBUCIÓN E INFERENCIA ESTADÍSTICA
# ==============================================================================
cat("\n------------------------------------------------------------------------------\n")
cat("E) MODELOS PROBABILÍSTICOS, NORMALIDAD, INTERVALOS DE CONFIANZA Y TAMAÑO DE MUESTRA\n")
cat("------------------------------------------------------------------------------\n\n")

# 1. Modelo Binomial: n = 10 estudiantes, p = P(llegó tarde)
n_bin <- 10
p_tarde <- mean(datos$llego_tarde == "Sí")
cat(sprintf("1. Modelo Binomial (n = %d, p = P(llegó tarde) = %.4f):\n", n_bin, p_tarde))
cat(sprintf("   E(X) = %.2f estudiantes | DE(X) = %.4f\n", n_bin * p_tarde, sqrt(n_bin * p_tarde * (1 - p_tarde))))
cat(sprintf("   P(X = 8)  = %.4f (%.2f%%)\n", dbinom(8, n_bin, p_tarde), dbinom(8, n_bin, p_tarde) * 100))
cat(sprintf("   P(X >= 8) = %.4f (%.2f%%)\n", 1 - pbinom(7, n_bin, p_tarde), (1 - pbinom(7, n_bin, p_tarde)) * 100))
cat(sprintf("   P(X <= 5) = %.4f (%.2f%%)\n\n", pbinom(5, n_bin, p_tarde), pbinom(5, n_bin, p_tarde) * 100))

# 2. Modelo de Poisson: n = 40 estudiantes, p = P(usa Trufi), lambda = n * p
n_pois <- 40
p_trufi <- mean(datos$medio_transporte == "Trufi")
lambda_trufi <- n_pois * p_trufi
cat(sprintf("2. Modelo de Poisson (n = %d, p = P(Trufi) = %.4f -> lambda = %.4f):\n", n_pois, p_trufi, lambda_trufi))
cat(sprintf("   P(X = 3)  = %.4f (%.2f%%)\n", dpois(3, lambda_trufi), dpois(3, lambda_trufi) * 100))
cat(sprintf("   P(X <= 2) = %.4f (%.2f%%)\n", ppois(2, lambda_trufi), ppois(2, lambda_trufi) * 100))
cat(sprintf("   P(X >= 5) = %.4f (%.2f%%)\n\n", 1 - ppois(4, lambda_trufi), (1 - ppois(4, lambda_trufi)) * 100))

# 3. Modelo Normal y Prueba de Normalidad Shapiro-Wilk para tiempo_ida_min
media_t <- mean(datos$tiempo_ida_min)
sd_t <- sd(datos$tiempo_ida_min)
shapiro_t <- shapiro.test(datos$tiempo_ida_min)
cat(sprintf("3. Modelo Normal para Tiempo de traslado (Media = %.2f min, S = %.2f min):\n", media_t, sd_t))
cat(sprintf("   Prueba de Shapiro-Wilk: W = %.4f, p-valor = %.4f -> %s (alpha = 0.05)\n",
            shapiro_t$statistic, shapiro_t$p.value,
            ifelse(shapiro_t$p.value >= 0.05, "No se rechaza normalidad", "Evidencia contra normalidad")))
cat(sprintf("   P(Tiempo > 60 min)      = %.4f (%.2f%%)\n",
            1 - pnorm(60, mean = media_t, sd = sd_t),
            (1 - pnorm(60, mean = media_t, sd = sd_t)) * 100))
cat(sprintf("   P(30 <= Tiempo <= 60)   = %.4f (%.2f%%)\n\n",
            pnorm(60, mean = media_t, sd = sd_t) - pnorm(30, mean = media_t, sd = sd_t),
            (pnorm(60, mean = media_t, sd = sd_t) - pnorm(30, mean = media_t, sd = sd_t)) * 100))

# 4. Intervalos de Confianza al 95%
ic_tiempo <- t.test(datos$tiempo_ida_min, conf.level = 0.95)$conf.int
ic_gasto_comp <- t.test(datos$gasto_semanal_bs, conf.level = 0.95)$conf.int
ic_gasto_sin <- t.test(gasto_sin_atipicos, conf.level = 0.95)$conf.int

z_95 <- qnorm(0.975)
ee_tarde <- sqrt(p_tarde * (1 - p_tarde) / n)
ic_p_tarde <- c(p_tarde - z_95 * ee_tarde, p_tarde + z_95 * ee_tarde)

p_micro <- mean(datos$medio_transporte == "Micro/bus")
ee_micro <- sqrt(p_micro * (1 - p_micro) / n)
ic_p_micro <- c(p_micro - z_95 * ee_micro, p_micro + z_95 * ee_micro)

cat("4. Intervalos de Confianza al 95%:\n")
cat("   a) Para medias (distribución t-Student, gl = n - 1):\n")
cat(sprintf("      - Tiempo de traslado (n=54)          : [%.2f ; %.2f] min\n", ic_tiempo[1], ic_tiempo[2]))
cat(sprintf("      - Gasto semanal completo (n=54)      : [%.2f ; %.2f] Bs\n", ic_gasto_comp[1], ic_gasto_comp[2]))
cat(sprintf("      - Gasto semanal sin atípicos (n=%d)  : [%.2f ; %.2f] Bs\n", length(gasto_sin_atipicos), ic_gasto_sin[1], ic_gasto_sin[2]))
cat("   b) Para proporciones (aproximación Normal Z):\n")
cat(sprintf("      - Proporción que llegó tarde (%.2f%%): [%.4f ; %.4f] (%.2f%% ; %.2f%%)\n",
            p_tarde * 100, ic_p_tarde[1], ic_p_tarde[2], ic_p_tarde[1] * 100, ic_p_tarde[2] * 100))
cat(sprintf("      - Proporción usa Micro/bus (%.2f%%)  : [%.4f ; %.4f] (%.2f%% ; %.2f%%)\n\n",
            p_micro * 100, ic_p_micro[1], ic_p_micro[2], ic_p_micro[1] * 100, ic_p_micro[2] * 100))

# 5. Cálculo de tamaño de muestra (n) al 95% de confianza (Z = 1.96)
error_tiempo <- 4.0  # Margen de error de +-4 minutos
n_media <- ceiling((z_95 * sd_t / error_tiempo)^2)

error_prop <- 0.05   # Margen de error del 5%
n_prop_conservador <- ceiling((z_95^2 * 0.5 * 0.5) / (error_prop^2))
n_prop_piloto <- ceiling((z_95^2 * p_tarde * (1 - p_tarde)) / (error_prop^2))

cat("5. Cálculo de tamaño de muestra (nivel de confianza 95%, Z = 1.96):\n")
cat(sprintf("   - Para estimar media de tiempo con error E = ±%.1f min (S = %.2f): n = %d estudiantes\n",
            error_tiempo, sd_t, n_media))
cat(sprintf("   - Para proporción (criterio conservador p = 0.50, E = ±5%%)       : n = %d estudiantes\n",
            n_prop_conservador))
cat(sprintf("   - Para proporción (p piloto = %.4f, E = ±5%%)                    : n = %d estudiantes\n\n",
            p_tarde, n_prop_piloto))

# ==============================================================================
# F) GRÁFICOS CON GGPLOT2 EN output/figuras_R/
# ==============================================================================
tema_apa <- theme_minimal(base_size = 11) +
  theme(
    plot.title = element_text(face = "bold", size = 12),
    panel.grid.minor = element_blank(),
    axis.line = element_line(color = "#444444")
  )

# 1. Histograma de tiempo de traslado (intervalos de Sturges)
breaks_tiempo <- c(st_tiempo$tabla$Li, tail(st_tiempo$tabla$Ls, 1))
g1 <- ggplot(datos, aes(x = tiempo_ida_min)) +
  geom_histogram(breaks = breaks_tiempo, closed = "left",
                 fill = "#1f5a8a", color = "white", alpha = 0.9) +
  geom_vline(aes(xintercept = mean(tiempo_ida_min)), color = "#d95f02", linetype = "dashed", linewidth = 1) +
  geom_vline(aes(xintercept = median(tiempo_ida_min)), color = "#1b9e77", linetype = "dotted", linewidth = 1.1) +
  labs(
    title = "Histograma del tiempo de traslado de ida (Regla de Sturges)",
    subtitle = sprintf("Media = %.2f min (naranja) | Mediana = %.1f min (verde) | k = %d clases",
                       media_t, median(datos$tiempo_ida_min), st_tiempo$k),
    x = "Tiempo de traslado de ida (minutos)",
    y = "Frecuencia absoluta (fi)"
  ) +
  tema_apa

ggsave(file.path(dir_figuras_r, "r_fig_01_histograma_tiempo.png"), g1, width = 7.5, height = 4.5, dpi = 300, bg = "white")

# 2. Boxplot comparativo del gasto semanal (con y sin valores atípicos)
df_gasto_comp <- bind_rows(
  data.frame(Grupo = "Con atípicos (n = 54)", Gasto = datos$gasto_semanal_bs),
  data.frame(Grupo = sprintf("Sin atípicos (n = %d)", length(gasto_sin_atipicos)), Gasto = gasto_sin_atipicos)
)

g2 <- ggplot(df_gasto_comp, aes(x = Grupo, y = Gasto, fill = Grupo)) +
  geom_boxplot(alpha = 0.75, outlier.color = "#d95f02", outlier.size = 2.5, show.legend = FALSE) +
  stat_summary(fun = mean, geom = "point", shape = 18, size = 3.5, color = "#d95f02") +
  scale_fill_manual(values = c("#a6bddb", "#74c476")) +
  labs(
    title = "Efecto de los valores atípicos en el gasto semanal de transporte",
    subtitle = "El rombo naranja indica la media; la línea central de la caja indica la mediana (18 Bs)",
    x = NULL,
    y = "Gasto semanal (Bs)"
  ) +
  tema_apa

ggsave(file.path(dir_figuras_r, "r_fig_02_boxplot_gasto.png"), g2, width = 7.5, height = 4.5, dpi = 300, bg = "white")

# 3. Diagrama de dispersión y recta de regresión (Anillo vs. Tiempo de ida)
etiquetas_anillos <- c(as.character(1:9), "10 (Fuera)")
g3 <- ggplot(datos, aes(x = anillo, y = tiempo_ida_min)) +
  geom_point(color = "#1f5a8a", size = 2.6, alpha = 0.8) +
  geom_smooth(method = "lm", se = FALSE, color = "#d95f02", linewidth = 1.2) +
  scale_x_continuous(breaks = 1:10, labels = etiquetas_anillos) +
  labs(
    title = "Regresión lineal simple: Anillo de residencia vs. Tiempo de traslado",
    subtitle = sprintf("Ecuación: Ŷ = %.4f + %.4f·X | Pearson r = %.4f (R² = %.1f%%)",
                       a_intercepto, b_pendiente, r_pearson, (r_pearson^2) * 100),
    x = "Anillo de residencia",
    y = "Tiempo de traslado de ida (min)"
  ) +
  tema_apa

ggsave(file.path(dir_figuras_r, "r_fig_03_dispersion_regresion.png"), g3, width = 7.8, height = 4.8, dpi = 300, bg = "white")

cat("------------------------------------------------------------------------------\n")
cat("ARCHIVOS GENERADOS POR R:\n")
cat(" - Resumen en texto :", ruta_salida_txt, "\n")
cat(" - Gráficos ggplot2 :", dir_figuras_r, "\n")
cat("   * r_fig_01_histograma_tiempo.png\n")
cat("   * r_fig_02_boxplot_gasto.png\n")
cat("   * r_fig_03_dispersion_regresion.png\n")
cat("==============================================================================\n")
