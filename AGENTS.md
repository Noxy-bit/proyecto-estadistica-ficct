# AGENTS.md — Reglas de Ingeniería para `proyecto-estadistica`

Protocolo permanente obligatorio para cualquier agente (**agy**, **OpenCode**, **Devin**) que trabaje dentro de este repositorio:

## 1. Protocolo General de Ingeniería

1. **Verificación en disco:** Verificar siempre archivos reales en disco antes de describir funciones, rutas o cifras; prohibido adivinar o inventar datos.
2. **Aislamiento de versiones y alcance:** Nunca mezclar versiones distintas de un proyecto ni modificar carpetas fuera del alcance solicitado.
3. **Pruebas reales obligatorias:** Ejecutar pruebas reales (código, scripts o builds) y contrastar salidas numéricas antes de dar una tarea por terminada.
4. **Seguridad operativa:** No correr comandos destructivos (`rm -rf`, `git push --force`, cambios con `sudo`) ni tocar credenciales sin confirmación explícita.
5. **Detenerse ante ambigüedades críticas:** Si falta un dato crítico o hay contradicción entre dos archivos, detenerse y preguntar de forma breve y concreta.

## 2. Reglas Específicas de este Repositorio

- **Única fuente de verdad vigente (`n = 31`):** `entrega_final_n31/` (datos originales en `entrega_final_n31/datos/encuesta_original_31.csv`, código R/Shiny en `entrega_final_n31/r_shiny/proyecto_shiny.R`, salidas verificadas en `entrega_final_n31/salidas_verificadas/` y guía completa en `entrega_final_n31/CONTEXTO_OFICIAL_DEVIN.md`).
- **Prohibido mezclar versiones:** Los directorios de la raíz (`data/`, `src/`, `scripts/`, `output/`, `docs/`, `web/`, `app.py`) corresponden a la **referencia v1 (`n = 54`)**. No borrarlos, no alterarlos y no mezclar sus cifras con `n = 31`.
- **Preservar Vercel:** No romper `vercel.json`, `.vercelignore` ni `web/` al trabajar en entregables de `entrega_final_n31/`.
