library(stats)
analizar_encuesta <- function(archivo, mostrar = FALSE) {
  normalizar <- function(x) {
    x <- trimws(enc2utf8(as.character(x)))
    x <- chartr("ÁÉÍÓÚÜÑáéíóúüñ", "aeiouunaeiouun", x)
    tolower(x)
  }
  original <- read.csv(archivo, encoding = "UTF-8", check.names = FALSE,
                       colClasses = "character", na.strings = "",
                       stringsAsFactors = FALSE)
  names(original) <- sub("^\ufeff", "", names(original))
  patrones <- c("marca temporal", "genero", "edad", "anillo", "ocupacion",
                "medio de transporte", "dias", "minutos", "bolivianos",
                "satisfaccion", "trafico", "llegado tarde")
  if (ncol(original) != 12 || nrow(original) == 0)
    stop("Elige el CSV de Forms: debe contener 12 columnas y respuestas.")
  if (!all(mapply(grepl, patrones, normalizar(names(original)))))
    stop("Cambio el orden o el nombre de las preguntas. Revisar antes de analizar.")

  for (p in c("datos", "resultados", "graficos")) dir.create(p, showWarnings = FALSE)
  copia <- tempfile("original_", tmpdir = "datos", fileext = ".csv")
  if (!file.copy(archivo, copia)) stop("No se pudo conservar el CSV original.")
  corrida <- basename(tempfile(paste0(format(Sys.time(), "%Y%m%d_%H%M%S"), "_")))
  salida <- file.path("resultados", corrida)
  imagenes <- file.path("graficos", corrida)
  dir.create(salida); dir.create(imagenes)
  guardar <- function(x, nombre) write.csv(x, file.path(salida, nombre),
                                           row.names = FALSE, na = "", fileEncoding = "UTF-8")
  datos <- original
  names(datos) <- c("fecha", "genero", "edad", "anillo", "ocupacion", "transporte",
                    "dias", "tiempo_min", "gasto_bs", "satisfaccion", "trafico", "tarde")
  datos[] <- lapply(datos, trimws)
  datos$id <- seq_len(nrow(datos))
  n <- nrow(datos)
  registro <- data.frame(id = integer(), variable = character(), original = character(),
                         usado = character(), estado = character(), motivo = character())
  anotar <- function(i, v, antes, despues, estado, motivo) {
    registro <<- rbind(registro, data.frame(id = i, variable = v, original = antes,
                                            usado = as.character(despues), estado = estado, motivo = motivo))
  }

  for (v in c("edad", "dias", "tiempo_min", "gasto_bs")) {
    texto <- datos[[v]]
    datos[[paste0(v, "_original")]] <- texto
    valores <- rep(NA_real_, n)
    for (i in seq_len(n)) {
      z <- normalizar(texto[i]); estado <- ""; motivo <- ""; valor <- NA_real_
      if (!is.na(z) && nzchar(z)) {
        z <- gsub(",", ".", z, fixed = TRUE)
        if (v == "edad") z <- sub("\\s*(anos?|a)\\s*$", "", z)
        if (v == "tiempo_min") {
          if (grepl("^[0-9]+([.][0-9]+)?\\s*(h|hr|hrs|hora|horas)\\s*y\\s*media$", z)) {
            h <- as.numeric(sub("^([0-9]+([.][0-9]+)?).*", "\\1", z))
            valor <- (h + 0.5) * 60
            estado <- "NORMALIZADO"
            motivo <- "Convertido de horas y media a minutos"
          } else if (grepl("^[0-9]+([.][0-9]+)?\\s*(h|hr|hrs|hora|horas)$", z)) {
            h <- as.numeric(sub("^([0-9]+([.][0-9]+)?).*", "\\1", z))
            valor <- h * 60
            estado <- "NORMALIZADO"
            motivo <- "Convertido de horas a minutos"
          } else {
            z <- sub("\\s*(minutos?|min)\\s*$", "", z)
          }
        }
        if (v == "gasto_bs") z <- sub("\\s*(bs[.]?|bolivianos?)\\s*$", "", z)
        z <- trimws(z)
        if (is.na(valor)) {
          if (grepl("^[0-9]+([.][0-9]+)?$", z)) {
            valor <- as.numeric(z)
          } else if (v %in% c("tiempo_min", "gasto_bs") &&
                     grepl("^[0-9]+([.][0-9]+)?\\s*(-|a)\\s*[0-9]+([.][0-9]+)?$", z)) {
            extremos <- as.numeric(strsplit(z, "\\s*(-|a)\\s*")[[1]])
            if (extremos[1] <= extremos[2]) {
              valor <- mean(extremos); estado <- "APROXIMADO"
              motivo <- "Punto medio del intervalo; no es una medicion exacta"
            }
          }
        }
      }
      invalido <- is.na(valor) || !is.finite(valor)
      if (!invalido) invalido <- switch(v,
                                        edad = valor <= 0 || valor != floor(valor),
                                        dias = valor < 1 || valor > 7 || valor != floor(valor),
                                        tiempo_min = valor <= 0, gasto_bs = valor < 0)
      if (invalido) {
        valor <- NA_real_; estado <- "PENDIENTE"
        motivo <- "Vacio, formato no reconocido o valor fuera del dominio"
      } else if (v == "tiempo_min" && valor <= 2) {
        estado <- "CONFIRMAR"
        motivo <- "Se conserva en minutos; confirmar si el encuestado quiso decir horas"
      } else if (!nzchar(estado) && !is.na(texto[i]) && trimws(texto[i]) != as.character(valor)) {
        estado <- "NORMALIZADO"; motivo <- "Formato numerico o unidad explicita normalizados"
      }
      valores[i] <- valor
      if (nzchar(estado)) anotar(i, v, texto[i], valor, estado, motivo)
    }
    datos[[v]] <- valores
  }
  categoricas <- list(
    genero = c("Masculino", "Femenino"),
    anillo = c(as.character(1:9), "Fuera de los anillos"),
    ocupacion = c("Solo estudiante", "Estudiante con trabajo independiente",
                  "Estudiante y trabajador dependiente"),
    transporte = c("Micro o bus", "Trufi", "Moto propia", "Otro"),
    satisfaccion = c("1 = Nada satisfecho", "2 = Muy poco satisfecho",
                     "3 = Poco satisfecho", "4 = Satisfecho", "5 = Muy satisfecho"),
    trafico = c("Bajo", "Normal", "Alto", "Muy alto"), tarde = c("Si", "No"))
  for (v in names(categoricas)) {
    antes <- datos[[v]]
    clave <- sub("[.]$", "", normalizar(antes))
    posicion <- match(clave, normalizar(categoricas[[v]]))
    datos[[v]] <- categoricas[[v]][posicion]
    for (i in which(is.na(posicion))) anotar(i, v, antes[i], NA, "PENDIENTE",
                                             "Categoria vacia o no reconocida; no se asigna otra por suposicion")
  }
  for (i in which(duplicated(original))) anotar(i, "registro", "Fila identica",
                                                "Conservada", "CONFIRMAR", "Verificar posible duplicado, incluida fecha y hora")
  guardar(datos, "01_datos_preparados.csv")
  guardar(registro, "02_registro_limpieza.csv")
  revision <- registro[registro$estado %in% c("PENDIENTE", "CONFIRMAR"), ]
  guardar(revision, "03_pendientes_revision.csv")

  describir <- function(x, variable) {
    x <- x[!is.na(x)]; m <- length(x)
    if (!m) return(data.frame(variable = variable, n_validos = 0, n_faltantes = n,
                              media = NA, mediana = NA, moda = NA_character_, minimo = NA, maximo = NA,
                              rango = NA, Q1 = NA, Q3 = NA, D9 = NA, RIC = NA, varianza = NA,
                              desviacion = NA, CV_porcentaje = NA, desviacion_media = NA, asimetria_Pearson = NA))
    q <- quantile(x, c(.25, .75, .9), type = 7, names = FALSE)
    t <- table(x)
    moda <- if (max(t) == 1 && m > 1) "Sin moda" else paste(names(t)[t == max(t)], collapse = "; ")
    media <- mean(x); desv <- if (m > 1) sd(x) else NA_real_
    data.frame(variable = variable, n_validos = m, n_faltantes = n - m,
               media = media, mediana = median(x), moda = moda,
               minimo = min(x), maximo = max(x), rango = diff(range(x)),
               Q1 = q[1], Q3 = q[2], D9 = q[3], RIC = q[2] - q[1],
               varianza = if (m > 1) var(x) else NA_real_, desviacion = desv,
               CV_porcentaje = if (media != 0) 100 * desv / media else NA_real_,
               desviacion_media = mean(abs(x - media)),
               asimetria_Pearson = if (!is.na(desv) && desv > 0) 3 * (media - median(x)) / desv else NA_real_)
  }
  resumen <- do.call(rbind, lapply(c("edad", "dias", "tiempo_min", "gasto_bs"),
                                   function(v) describir(datos[[v]], v)))
  guardar(resumen, "04_medidas_estadisticas.csv")

  frecuencias <- list()
  for (v in c(names(categoricas), "dias")) {
    niveles <- if (v == "dias") as.character(1:7) else categoricas[[v]]
    x <- datos[[v]]; f <- as.integer(table(factor(x, levels = niveles)))
    total <- sum(f)
    t <- data.frame(categoria = niveles, fi = f,
                    fr = if (total) f / total else NA_real_,
                    porcentaje = if (total) 100 * f / total else NA_real_)
    if (v %in% c("anillo", "dias", "satisfaccion", "trafico")) {
      t$Fi <- cumsum(f); t$porcentaje_acumulado <- cumsum(t$porcentaje)
    }
    t$n_validos <- total; t$n_faltantes <- n - total
    frecuencias[[v]] <- t
    guardar(t, paste0("frecuencias_", v, ".csv"))
  }

  agrupadas <- list(); cortes <- list()
  for (v in c("tiempo_min", "gasto_bs")) {
    x <- datos[[v]][!is.na(datos[[v]])]
    if (!length(x)) next
    k <- max(1, ceiling(1 + log2(length(x))))
    if (diff(range(x)) == 0) {
      b <- c(x[1] - .5, x[1] + .5); k <- 1
    } else {
      amplitud <- ceiling(diff(range(x)) / k)
      b <- min(x) + (0:k) * amplitud
    }
    cortes[[v]] <- b
    grupos <- cut(x, breaks = b, right = FALSE, include.lowest = TRUE)
    f <- as.integer(table(grupos))
    t <- data.frame(intervalo = levels(grupos), Li = head(b, -1), Ls = tail(b, -1),
                    marca_clase = (head(b, -1) + tail(b, -1)) / 2, fi = f, Fi = cumsum(f),
                    fr = f / length(x), porcentaje = 100 * f / length(x),
                    porcentaje_acumulado = 100 * cumsum(f) / length(x))
    agrupadas[[v]] <- t
    guardar(t, paste0("intervalos_", v, ".csv"))
  }

  ok <- complete.cases(datos[, c("transporte", "tarde")])
  conjunta <- table(transporte = factor(datos$transporte[ok], levels = categoricas$transporte),
                    tarde = factor(datos$tarde[ok], levels = c("Si", "No")))
  cruce <- as.data.frame(conjunta)
  guardar(cruce, "05_transporte_y_tardanza.csv")
  guardar(as.data.frame(table(trafico = factor(datos$trafico, levels = categoricas$trafico),
                              tarde = factor(datos$tarde, levels = c("Si", "No")))), "06_trafico_y_tardanza.csv")
  A <- datos$tarde[ok] == "Si"; B <- datos$transporte[ok] == "Micro o bus"
  dividir <- function(a, b) if (!is.na(b) && b > 0) a / b else NA_real_
  numeradores <- c(sum(A), sum(!A), sum(B), sum(A & B), sum(A | B), sum(A & B), sum(A & B))
  denominadores <- c(rep(sum(ok), 5), sum(B), sum(A))
  probabilidades <- data.frame(
    evento = c("P(A): tarde", "P(no A): no tarde", "P(B): micro",
               "P(A y B)", "P(A o B)", "P(A dado B)", "P(B dado A)"),
    casos_favorables = numeradores, casos_referencia = denominadores,
    probabilidad = mapply(dividir, numeradores, denominadores))
  probabilidades$porcentaje <- 100 * probabilidades$probabilidad
  guardar(probabilidades, "07_probabilidades.csv")
  pA <- dividir(sum(A), sum(ok)); pB <- dividir(sum(B), sum(ok))
  pAB <- dividir(sum(A & B), sum(ok))
  bayes <- dividir(dividir(sum(A & B), sum(A)) * pA, pB)
  comprobaciones <- data.frame(calculo = c("Union: P(A)+P(B)-P(A y B)",
                                           "Bayes: P(A dado B)", "Producto P(A)*P(B)", "Interseccion P(A y B)",
                                           "Diferencia descriptiva interseccion-producto"),
                               valor = c(pA + pB - pAB, bayes, pA * pB, pAB, pAB - pA * pB))
  guardar(comprobaciones, "08_comprobaciones_probabilidad.csv")

  exportar <- function(nombre, funcion) {
    png(file.path(imagenes, nombre), width = 1800, height = 1000, res = 180, pointsize = 15)
    tryCatch(funcion(), finally = dev.off())
    if (mostrar) {
      ajustes <- par(no.readonly = TRUE)
      on.exit(par(ajustes), add = TRUE)
      funcion()
    }
  }
  for (v in c("transporte", "satisfaccion", "trafico", "tarde")) {
    t <- frecuencias[[v]]
    exportar(paste0("barras_", v, ".png"), function() {
      par(mar = c(5, 13, 4, 2))
      barplot(t$fi, names.arg = t$categoria, horiz = TRUE, las = 1,
              col = "steelblue", main = paste("Frecuencias:", v), xlab = "Estudiantes")
    })
  }
  for (v in names(cortes)) {
    x <- datos[[v]][!is.na(datos[[v]])]
    unidad <- if (v == "tiempo_min") "Minutos de ida" else "Gasto semanal (Bs)"
    exportar(paste0("histograma_", v, ".png"), function() {
      hist(x, breaks = cortes[[v]], right = FALSE, include.lowest = TRUE,
           col = "lightblue", border = "white", main = unidad,
           xlab = unidad, ylab = "Frecuencia")
      abline(v = mean(x), col = "red", lwd = 2)
      abline(v = median(x), col = "darkgreen", lwd = 2, lty = 2)
      legend("topright", c("Media", "Mediana"), col = c("red", "darkgreen"),
             lty = c(1, 2), bty = "n")
    })
    exportar(paste0("cajas_", v, ".png"), function() {
      boxplot(x, horizontal = TRUE, col = "lightblue", main = unidad, xlab = unidad)
    })
  }
  if (sum(conjunta) > 0) exportar("transporte_y_tardanza.png", function() {
    par(mar = c(7, 4, 4, 2))
    barplot(t(conjunta), beside = TRUE, col = c("tomato", "steelblue"),
            las = 2, main = "Transporte y tardanza en el ultimo mes", ylab = "Estudiantes",
            legend.text = c("Si", "No"), args.legend = list(x = "topright", bty = "n"))
  })

  fmt <- function(x) ifelse(is.na(x), "no calculable", formatC(x, digits = 2, format = "f"))
  lineas <- c("ANALISIS PRELIMINAR DEL TRANSPORTE ESTUDIANTIL FICCT",
              paste("Archivo:", basename(archivo)), paste("Ejecucion:", Sys.time()),
              paste("Respuestas importadas:", n), paste("Copia original:", copia), "",
              "TRATAMIENTO DE DATOS",
              "Los intervalos numericos de tiempo y gasto se representan por su punto medio.",
              "Se conservan las respuestas originales y el registro de transformaciones.",
              "Los valores 1 y 2 de tiempo se mantienen como minutos, pendientes de confirmar.",
              "Los datos faltantes se excluyen SOLO de los calculos que requieren esa variable.",
              "No se eliminan automaticamente valores extremos ni posibles duplicados.",
              paste("Observaciones pendientes:", nrow(revision)), "",
              "MEDIDAS DESCRIPTIVAS")
  for (i in seq_len(nrow(resumen))) {
    r <- resumen[i, ]
    lineas <- c(lineas, sprintf(
      "%s: n valido = %s; media = %s; mediana = %s; moda = %s; desviacion = %s.",
      r$variable, r$n_validos, fmt(r$media), fmt(r$mediana), r$moda, fmt(r$desviacion)))
  }
  validos_tarde <- sum(!is.na(datos$tarde))
  tarde_si <- sum(datos$tarde == "Si", na.rm = TRUE)
  lineas <- c(lineas, "", "INTERPRETACIONES PRELIMINARES",
              sprintf("De %s respuestas validas sobre tardanza, %s reportaron al menos una durante el ultimo mes (%s%%).",
                      validos_tarde, tarde_si, fmt(100 * dividir(tarde_si, validos_tarde))),
              sprintf("Entre quienes usan micro o bus y respondieron sobre tardanza, %s de %s reportaron tardanza (%s%%).",
                      sum(A & B), sum(B), fmt(100 * dividir(sum(A & B), sum(B)))),
              "La mediana representa el valor central; la media puede cambiar por valores extremos.",
              "Los diagramas de cajas senalan valores extremos, que no son necesariamente errores.",
              "Las probabilidades conjuntas se calculan sobre respuestas completas de transporte y tardanza.",
              "Las relaciones observadas no demuestran causas ni dependencia en toda la poblacion.", "",
              "CRITERIOS Y LIMITES",
              "Varianza y desviacion muestrales: denominador n-1. Cuantiles: type=7 de R.",
              "Sturges: k=techo(1+log2(n valido)); amplitud redondeada hacia arriba.",
              "Las medidas descriptivas se calculan con datos individuales, no marcas de clase.",
              "CV=100*desviacion/media; Pearson As2=3*(media-mediana)/desviacion.",
              "Los porcentajes de frecuencias usan datos validos; se informa el numero faltante.",
              "La muestra voluntaria describe principalmente a quienes respondieron.",
              "No se calcula un margen de error poblacional como si hubiera muestreo aleatorio.",
              "Consultar 10_explicacion_regresiones.txt. Pendiente: revision de resultados, conclusiones finales y defensa.")
  writeLines(enc2utf8(lineas), file.path(salida, "09_interpretacion_preliminar.txt"), useBytes = TRUE)
  cat("\nANALISIS EJECUTADO\nRespuestas:", n, "\nPendientes de revision:", nrow(revision), "\n\n")
  print(resumen[, c("variable", "n_validos", "n_faltantes", "media", "mediana", "desviacion")], row.names = FALSE)
  cat("\nTABLAS Y TEXTO:", normalizePath(salida), "\nGRAFICOS:", normalizePath(imagenes), "\n")
  list(datos = datos, resumen = resumen, revision = revision, registro = registro,
       frecuencias = frecuencias, agrupadas = agrupadas, cruce = cruce,
       probabilidades = probabilidades, comprobaciones = comprobaciones,
       salida = salida, imagenes = imagenes)
}

completar_analisis <- function(a) {
  d <- a$datos
  guardar <- function(x, nombre) write.csv(x, file.path(a$salida, nombre),
                                           row.names = FALSE, na = "", fileEncoding = "UTF-8")
  imagen <- function(nombre, dibujo) {
    png(file.path(a$imagenes, nombre), width = 1800, height = 1000, res = 180, pointsize = 15)
    tryCatch(dibujo(), finally = dev.off())
  }
  for (v in names(a$agrupadas)) {
    t <- a$agrupadas[[v]]
    unidad <- if (v == "tiempo_min") "Minutos de ida" else "Gasto semanal (Bs)"
    imagen(paste0("poligono_", v, ".png"), function() {
      amplitud <- t$Ls[1] - t$Li[1]
      plot(c(t$marca_clase[1]-amplitud, t$marca_clase, tail(t$marca_clase,1)+amplitud),
           c(0,t$fi,0), type="o", pch=19, col="steelblue", lwd=2,
           main=paste("Poligono de frecuencias:", unidad), xlab=unidad, ylab="Frecuencia")
    })
    imagen(paste0("ojiva_", v, ".png"), function() {
      plot(c(t$Li[1], t$Ls), c(0,t$porcentaje_acumulado), type="o", pch=19,
           col="darkgreen", lwd=2, ylim=c(0,100),
           main=paste("Ojiva:",unidad), xlab=paste(unidad,"- limites de clase"),
           ylab="Porcentaje acumulado")
      abline(h=c(25,50,75),col="gray80",lty=3)
    })
  }
  modelos <- list(logistica=NULL, exponencial=NULL)
  formatos <- function(x) formatC(x, digits=4, format="f")
  notas <- c("DOS TIPOS DE REGRESION: EXPLICACION Y APLICACION",
             "Los ajustes siguientes son exploratorios, no modelos validados para predecir fuera de esta muestra.",
             "Conservar cautela por la muestra voluntaria, su tamano y los tiempos pendientes de confirmar.", "",
             "1. REGRESION LOGISTICA BINARIA",
             "Definicion y proposito: estima la probabilidad de un resultado de dos categorias.",
             "Modelo: p=1/(1+exp(-(b0+b1*x))); x=tiempo de ida en unidades de 10 minutos.",
             "Aplicacion: resultados Si/No, como reportar una tardanza, aprobar o abandonar un curso.",
             "Ejemplo del proyecto: Y=haber reportado tardanza por transporte en el ultimo mes (Si=1, No=0).",
             "Variable independiente X=tiempo habitual de ida; se usa un predictor por el pequeno tamano de muestra.",
             "Interpretacion: b1 es el cambio del logaritmo de las odds por 10 minutos; exp(b1) es la razon de odds.",
             "Odds=p/(1-p). Una razon de odds no equivale a un aumento igual en puntos porcentuales.",
             "Una probabilidad ajustada describe reportar tardanza en el periodo preguntado, no llegar tarde manana.")
  z <- d[complete.cases(d[,c("tiempo_min","tarde")]),c("id","tiempo_min","tarde")]
  z$tiempo10 <- z$tiempo_min/10; z$evento <- as.integer(z$tarde=="Si")
  estado_log <- paste("No ajustado: se requieren al menos 10 datos, tres casos de cada resultado",
                      "y variacion en el tiempo (regla operativa, no garantia de validez).")
  n_si <- sum(z$evento==1); n_no <- sum(z$evento==0)
  notas <- c(notas,sprintf("Datos completos: %s; Si=%s; No=%s; excluidos por falta de datos=%s.",
                           nrow(z),n_si,n_no,nrow(d)-nrow(z)))
  if (nrow(z)>=10 && min(n_si,n_no)>=3 && length(unique(z$tiempo10))>=3) {
    avisos <- character()
    m <- tryCatch(withCallingHandlers(stats::glm(evento~tiempo10, data=z,
                                                 family=stats::binomial(link="logit")),warning=function(w) {
                                                   avisos <<- c(avisos,conditionMessage(w)); invokeRestart("muffleWarning")
                                                 }),error=function(e) NULL)
    estable <- !is.null(m) && isTRUE(m$converged) && !isTRUE(m$boundary) &&
      all(is.finite(coef(m))) && !length(avisos)
    if (estable) {
      modelos$logistica <- m
      co <- as.data.frame(coef(summary(m)));co$termino <- rownames(co);rownames(co)<-NULL
      co$razon_odds <- exp(co$Estimate)
      guardar(co,"regresion_logistica_coeficientes.csv")
      pred <- data.frame(tiempo_min=seq(min(z$tiempo_min),max(z$tiempo_min),length.out=100))
      pred$tiempo10 <- pred$tiempo_min/10
      pred$probabilidad <- as.numeric(predict(m,newdata=pred,type="response"))
      guardar(pred,"regresion_logistica_curva.csv")
      guardar(data.frame(id=z$id, observado=z$evento, probabilidad=fitted(m)),
              "regresion_logistica_ajuste_muestra.csv")
      estado_log <- "Ajustado de forma exploratoria; no validado fuera de la muestra."
      notas <- c(notas,estado_log,
                 sprintf("Ecuacion estimada: log(p/(1-p)) = %s + %s * tiempo10.",
                         formatos(coef(m)[1]),formatos(coef(m)[2])),
                 sprintf("Por 10 minutos adicionales, las odds ajustadas se multiplican por %s.",
                         formatos(exp(coef(m)[2]))),
                 sprintf("En el tiempo mediano de esta muestra (%s min), la probabilidad ajustada es %s%%.",
                         formatos(median(z$tiempo_min)), formatos(100*predict(m,
                                                                              newdata=data.frame(tiempo10=median(z$tiempo10)),type="response"))),
                 "Los errores estandar y p-valores de la tabla son aproximaciones del modelo; no corrigen sesgo de seleccion.")
      imagen("regresion_logistica.png",function() {
        plot(z$tiempo_min,z$evento,pch=19,col=adjustcolor("steelblue",.6),
             ylim=c(0,1),xlab="Tiempo de ida (minutos)",ylab="Probabilidad / respuesta 0-1",
             main="Logistica: reporte de tardanza")
        lines(pred$tiempo_min,pred$probabilidad,col="tomato",lwd=3)
        legend("topleft",c("Respuestas observadas","Probabilidad ajustada"),
               col=c("steelblue","tomato"),pch=c(19,NA),lty=c(NA,1),bty="n")
      })
    } else estado_log <- paste("No se presenta como ajuste fiable: convergencia, separacion o advertencias.",
                               paste(avisos,collapse="; "))
  }
  if (is.null(modelos$logistica)) notas <- c(notas,estado_log)

  notas <- c(notas,"", "2. REGRESION EXPONENCIAL CON ERROR MULTIPLICATIVO",
             "Definicion y proposito: representa una respuesta positiva cuyo nivel cambia multiplicativamente.",
             "Modelo: log(Y)=a+b*x+error; al volver a la escala original, la curva es exp(a+b*x).",
             "Aplicacion: crecimiento o decrecimiento proporcional; debe comprobarse si esa forma describe los datos.",
             "Ejemplo contextualizado con la encuesta: Y=gasto semanal en Bs, X=tiempo de ida en unidades de 10 minutos.",
             "Se explora si los viajes mas largos se asocian con un cambio proporcional del gasto; no se presupone que asi sea.",
             "Interpretacion: exp(b) multiplica la media geometrica condicional del gasto por 10 minutos adicionales.",
             "El cambio porcentual es 100*(exp(b)-1). exp(a) corresponde a X=0, posiblemente fuera del rango observado.",
             "exp(a+b*x) es la curva geometrica; representa la mediana condicional si el error logaritmico tiene mediana cero.",
             "La media aritmetica requiere retransformar con correccion: usamos el factor de smearing medio exp(residuo).",
             "Esa correccion supone una distribucion del error multiplicativo comparable a lo largo de X.",
             "Los gastos cero se conservan en descriptiva, pero quedan fuera de este modelo porque log(0) no existe.")
  ze <- d[complete.cases(d[,c("tiempo_min","gasto_bs")]) &
            !is.na(d$gasto_bs) & d$gasto_bs>0,c("id","tiempo_min","gasto_bs")]
  ze$tiempo10 <- ze$tiempo_min/10
  estado_exp <- "No ajustado: requiere al menos 5 pares con gasto positivo y variacion en ambas variables."
  notas <- c(notas,sprintf("Pares positivos completos usados: %s; excluidos del modelo: %s.",
                           nrow(ze),nrow(d)-nrow(ze)))
  if (nrow(ze)>=5 && length(unique(ze$tiempo10))>=3 && length(unique(ze$gasto_bs))>=2) {
    m <- stats::lm(log(gasto_bs)~tiempo10,data=ze)
    modelos$exponencial <- m
    smearing <- mean(exp(residuals(m)))
    co <- as.data.frame(coef(summary(m)));co$termino <- rownames(co);rownames(co)<-NULL
    guardar(co,"regresion_exponencial_coeficientes.csv")
    pred <- data.frame(tiempo_min=seq(min(ze$tiempo_min),max(ze$tiempo_min),length.out=100))
    pred$tiempo10 <- pred$tiempo_min/10
    pred$curva_geometrica <- exp(predict(m,newdata=pred))
    pred$media_corregida <- pred$curva_geometrica*smearing
    guardar(pred,"regresion_exponencial_curva.csv")
    guardar(data.frame(id=ze$id,gasto=ze$gasto_bs,ajuste_log=fitted(m),residuo_log=residuals(m)),
            "regresion_exponencial_diagnostico.csv")
    estado_exp <- "Ajustado exploratorio: revisar residuos antes de aceptar la forma exponencial."
    notas <- c(notas,estado_exp,
               sprintf("Ecuacion: log(gasto semanal) = %s + %s * tiempo10.",formatos(coef(m)[1]),formatos(coef(m)[2])),
               sprintf("Cambio geometrico estimado por 10 minutos adicionales: %s%%.",
                       formatos(100*(exp(coef(m)[2])-1))),
               sprintf("R cuadrado en ESCALA LOGARITMICA: %s; factor de smearing: %s.",
                       formatos(summary(m)$r.squared),formatos(smearing)),
               "El R cuadrado no corresponde a la variabilidad del gasto en su escala original.",
               "La dispersion por medio de transporte, dias de asistencia y otras variables puede limitar este ajuste.",
               "En el grafico de residuos, patrones o variacion desigual cuestionan el modelo.")
    imagen("regresion_exponencial.png",function() {
      plot(ze$tiempo_min,ze$gasto_bs,pch=19,col="steelblue",
           ylim=range(c(ze$gasto_bs,pred$media_corregida,pred$curva_geometrica)),
           xlab="Tiempo de ida (minutos)",ylab="Gasto semanal (Bs)",main="Modelo exponencial exploratorio")
      lines(pred$tiempo_min,pred$curva_geometrica,col="darkgreen",lwd=2)
      lines(pred$tiempo_min,pred$media_corregida,col="tomato",lwd=2,lty=2)
      legend("topleft",c("Datos","Curva geometrica","Media con smearing"),
             col=c("steelblue","darkgreen","tomato"),pch=c(19,NA,NA),lty=c(NA,1,2),bty="n")
    })
    imagen("diagnostico_exponencial.png",function() {
      par(mfrow=c(1,2))
      plot(fitted(m),residuals(m),pch=19,col="steelblue",xlab="Ajuste logaritmico",
           ylab="Residuo logaritmico",main="Residuos vs ajuste");abline(h=0,lty=2)
      qqnorm(residuals(m),pch=19,main="QQ de residuos logaritmicos");qqline(residuals(m),col="tomato")
    })
  } else notas <- c(notas,estado_exp)
  notas <- c(notas,"", "ALCANCE DE LA ENTREGA",
             "La documentacion debe contener definicion, ambito, variables del ejemplo e interpretacion de ambos modelos.",
             "El programa respalda esa explicacion con coeficientes y graficos cuando los datos permiten ajustar.",
             "Ningun ajuste garantiza causalidad ni una buena capacidad predictiva.",
             "No se comparan el R cuadrado logaritmico de la exponencial y medidas de la logistica como si fueran iguales.",
             "Fuentes tecnicas: https://stat.ethz.ch/R-manual/R-devel/library/stats/html/glm.html",
             "https://stat.ethz.ch/R-manual/R-devel/library/stats/html/lm.html")
  writeLines(enc2utf8(notas),file.path(a$salida,"10_explicacion_regresiones.txt"),useBytes=TRUE)
  a$modelos <- modelos; a$notas_regresion <- notas
  a$estado_modelos <- data.frame(modelo=c("Logistica","Exponencial"),
                                 n_usados=c(nrow(z),nrow(ze)),estado=c(estado_log,estado_exp))
  guardar(a$estado_modelos,"regresiones_estado.csv")
  a
}

crear_app <- function() {
  if (!requireNamespace("shiny",quietly=TRUE))
    stop('Primero ejecuta en Console: install.packages("shiny", repos="https://cloud.r-project.org")')
  library(shiny)
  ui <- fluidPage(
    tags$head(tags$style(HTML("
      body { background:#f4f7fa; }
      .container-fluid { max-width:1600px; margin:0 auto; }
      .well { background:white; }
      .tab-content { background:white; padding:18px; }
      pre { white-space:pre-wrap; overflow-wrap:anywhere; }
      .table { font-size:14px; }
      #imagen {
        width:100%;
        height:auto !important;
        display:flex;
        justify-content:center;
        align-items:center;
      }
      #imagen img {
        display:block;
        width:100% !important;
        height:auto !important;
        max-width:100%;
        max-height:none;
        object-fit:contain;
      }
      @media (max-width:767px) {
        .tab-content { padding:10px; }
        #imagen { height:auto !important; }
        .nav-tabs { display:flex; flex-wrap:wrap; }
      }
    "))),
    titlePanel("Transporte estudiantil FICCT - UAGRM"),
    p("Analisis de la encuesta: tiempo de ida, gasto semanal, satisfaccion y tardanza."),
    sidebarLayout(sidebarPanel(width=3,
                               fileInput("csv","1. Selecciona el CSV de Google Forms",accept=".csv"),
                               actionButton("ejecutar","2. Analizar respuestas",class="btn-primary"),
                               hr(),textOutput("estado"),
                               p("Para actualizar: descarga el CSV nuevo, selecciona el archivo y pulsa Analizar respuestas."),
                               p("Los puntos medios son aproximaciones documentadas. Los tiempos de 1 y 2 minutos siguen por confirmar."),
                               hr(),downloadButton("descargar_tabla","Descargar tabla visible"),br(),br(),
                               downloadButton("descargar_grafico","Descargar grafico"),br(),br(),
                               downloadButton("descargar_texto","Descargar interpretaciones")),
                  mainPanel(width=9,tabsetPanel(
                    tabPanel("Inicio",h3("Que estudia este proyecto"),
                             p("Describimos el transporte de quienes respondieron y exploramos relaciones entre variables."),
                             h4("Resultados de la carga"),verbatimTextOutput("indicadores"),
                             h4("Estado de los modelos"),tableOutput("modelos_estado"),
                             p("La muestra es voluntaria. Los resultados no representan automaticamente a toda la facultad.")),
                    tabPanel("Tablas",selectInput("tabla","Selecciona una tabla",choices=c("Resumen"="resumen")),
                             div(style="overflow-x:auto",tableOutput("tabla_visible"))),
                    tabPanel("Graficos",selectInput("grafico","Selecciona un grafico",choices=character()),
                             imageOutput("imagen",height="auto"),
                             p("En transporte y tardanza: Si indica al menos una tardanza en el ultimo mes; No indica ninguna reportada.")),
                    tabPanel("Revision",p("Estas observaciones se conservan para revision, no se corrigen por suposicion."),
                             tableOutput("revision"),h4("Registro completo de transformaciones"),tableOutput("registro")),
                    tabPanel("Regresiones",verbatimTextOutput("regresiones")),
                    tabPanel("Interpretacion",verbatimTextOutput("interpretacion")),
                    tabPanel("Entrega",h3("Material para presentar"),
                             tags$ul(tags$li("Tema, objetivo, poblacion y descripcion del cuestionario."),
                                     tags$li("Fuente de datos CSV, codigo R y aplicacion funcional Shiny."),
                                     tags$li("Tablas, graficos, probabilidades y tratamiento documentado de los datos."),
                                     tags$li("Dos regresiones: definicion, aplicacion, variables e interpretacion."),
                                     tags$li("Conclusiones revisadas por el equipo y limitaciones del estudio.")),
                             h4("Archivos generados en esta computadora"),verbatimTextOutput("carpetas"),
                             p("La aplicacion corre localmente. No publica los datos ni crea un sitio en Vercel."))
                  )))
  )
  server <- function(input,output,session) {
    resultado <- reactiveVal(NULL)
    mensaje <- reactiveVal("Selecciona un CSV para comenzar.")
    observeEvent(input$ejecutar, {
      req(input$csv)
      resultado(NULL)
      mensaje("Analizando...")
      tryCatch({
        r <- withProgress(message="Calculando tablas, graficos y modelos",value=.1, {
          base <- analizar_encuesta(input$csv$datapath,mostrar=FALSE)
          incProgress(.6)
          completar_analisis(base)
        })
        resultado(r)
        tablas <- c("Medidas estadisticas"="resumen","Probabilidades"="probabilidades",
                    "Comprobaciones de probabilidad"="comprobaciones","Transporte y tardanza"="cruce",
                    "Datos preparados"="datos","Estado de regresiones"="estado_modelos")
        tablas <- c(tablas,setNames(paste0("f_",names(r$frecuencias)),paste("Frecuencias",names(r$frecuencias))),
                    setNames(paste0("a_",names(r$agrupadas)),paste("Intervalos",names(r$agrupadas))))
        updateSelectInput(session,"tabla",choices=tablas,selected="resumen")
        archivos <- list.files(r$imagenes,pattern="[.]png$",full.names=FALSE)
        updateSelectInput(session,"grafico",choices=setNames(archivos,gsub("_"," ",sub("[.]png$","",archivos))))
        mensaje(paste(nrow(r$datos),"respuestas procesadas.",nrow(r$revision),"observaciones pendientes."))
      },error=function(e) {mensaje(paste("No se pudo procesar:",conditionMessage(e)))})
    })
    tabla_actual <- reactive({
      r <- resultado();req(r,input$tabla)
      if (startsWith(input$tabla,"f_")) return(r$frecuencias[[substring(input$tabla,3)]])
      if (startsWith(input$tabla,"a_")) return(r$agrupadas[[substring(input$tabla,3)]])
      r[[input$tabla]]
    })
    output$estado <- renderText(mensaje())
    output$indicadores <- renderPrint({r<-resultado();req(r)
    cat("Respuestas:",nrow(r$datos),"\nPendientes:",nrow(r$revision),"\n\n")
    print(r$resumen[,c("variable","n_validos","media","mediana")],row.names=FALSE)
    })
    output$tabla_visible <- renderTable(tabla_actual(),digits=3,striped=TRUE,bordered=TRUE)
    output$revision <- renderTable({req(resultado());resultado()$revision})
    output$registro <- renderTable({req(resultado());resultado()$registro})
    output$modelos_estado <- renderTable({req(resultado());resultado()$estado_modelos})
    output$imagen <- renderImage({r<-resultado();req(r,input$grafico)
    permitidos<-list.files(r$imagenes,pattern="[.]png$")
    req(input$grafico %in% permitidos)
    list(src=normalizePath(file.path(r$imagenes,input$grafico)),contentType="image/png",
         alt=input$grafico)
    },deleteFile=FALSE)
    output$regresiones <- renderText({req(resultado());paste(resultado()$notas_regresion,collapse="\n")})
    output$interpretacion <- renderText({req(resultado());paste(readLines(
      file.path(resultado()$salida,"09_interpretacion_preliminar.txt"),encoding="UTF-8"),collapse="\n")})
    output$carpetas <- renderText({req(resultado());paste("Tablas y textos:",normalizePath(resultado()$salida),
                                                          "\nGraficos:",normalizePath(resultado()$imagenes))})
    output$descargar_tabla <- downloadHandler(filename=function() paste0(input$tabla,".csv"),
                                              content=function(file) {req(tabla_actual());write.csv(tabla_actual(),file,row.names=FALSE,fileEncoding="UTF-8")})
    output$descargar_grafico <- downloadHandler(filename=function() input$grafico,
                                                content=function(file) {r<-resultado();req(r,input$grafico)
                                                req(input$grafico %in% list.files(r$imagenes,pattern="[.]png$"))
                                                file.copy(file.path(r$imagenes,input$grafico),file)})
    output$descargar_texto <- downloadHandler(filename="interpretacion_y_regresiones.txt",
                                              content=function(file) {r<-resultado();req(r)
                                              lineas<-c(readLines(file.path(r$salida,"09_interpretacion_preliminar.txt"),encoding="UTF-8"),
                                                        "",r$notas_regresion)
                                              writeLines(enc2utf8(lineas),file,useBytes=TRUE)})
  }
  shinyApp(ui=ui,server=server)
}

if (interactive()) {
  shiny_app <- crear_app()
  shiny::runApp(shiny_app,host="127.0.0.1",launch.browser=TRUE)
}
