# Bitácora de Decisiones de Limpieza y Modelado de Datos

## 1. Diagnóstico Inicial
- **Archivo fuente:** `data/empleados_analitica.csv`
- **Dimensiones iniciales:** 1,240 filas × 15 columnas.
- **Problemas detectados:**
  1. **Inconsistencias de texto:** 20 variantes en `ciudad` (ej. `CDMX`, `MTY`, `GDL`, falta de acentos, espacios) y 18 variantes en `departamento` (ej. `TI`, `RRHH`, `RR.HH.`, minúsculas).
  2. **Duplicados:** 28 registros idénticos y 12 duplicados parciales compartiendo el mismo `id_empleado`.
  3. **Valores faltantes:** Entre 2% y 7% de nulos en 9 columnas (máximo en `evaluacion_desempeno` con 86 y `salario_mensual_mxn` con 75).
  4. **Valores atípicos / errores de captura:** 56 valores fuera de dominio o escala (`edad`: 10, `experiencia_anios`: 10, `salario_mensual_mxn`: 14, `horas_semanales`: 8, `satisfaccion_laboral`: 8, `evaluacion_desempeno`: 6).

## 2. Decisiones Aplicadas y Justificación
| Etapa | Decisión | Justificación |
| :--- | :--- | :--- |
| **Texto categórico** | Estandarización mediante diccionarios explícitos tras `.strip().lower()`. | Evita fragmentar agregaciones por sede o departamento antes de deduplicar o imputar. |
| **Duplicados exactos** | Eliminación directa (`drop_duplicates()`). | 28 copias idénticas distorsionarían conteos y promedios. |
| **Duplicados parciales** | Conservar el registro con mayor número de columnas no nulas por `id_empleado`. | Preserva la información más completa y garantiza unicidad de la clave primaria (`1,200` empleados). |
| **Outliers por regla de dominio** | Convertir a `NaN` valores físicamente imposibles (`edad` fuera de `[18, 70]`, `experiencia` fuera de `[0, 45]`, `horas` fuera de `[20, 75]`, `desempeño` fuera de `[1, 5]`, `satisfacción` fuera de `[1, 10]`). | Evita perder el registro completo del empleado cuando solo una métrica presenta error de captura. |
| **Outliers salariales** | Convertir a `NaN` salarios `< 7,500 MXN` y valores superiores a `Q3 + 3.0 * IQR` calculado **por `nivel_puesto`**. | Evaluar el IQR agrupado por jerarquía impide penalizar salarios altos legítimos de `Director` mientras captura errores de orden de magnitud ($480k–$1.25M). |
| **Imputación categórica** | Moda global para `ciudad`/`departamento`; moda agrupada por `departamento` para `modalidad`. | La modalidad de trabajo depende fuertemente del área (ej. `Tecnología` tiende a remoto, `Operaciones` a presencial). |
| **Imputación numérica** | Mediana agrupada por estratos (`departamento`, `nivel_puesto`, `ciudad` para salario; `nivel_puesto` para edad/experiencia; `departamento` para horas, desempeño y satisfacción) + reglas de coherencia (`experiencia >= antigüedad`, `edad >= experiencia + 18`). | La mediana es robusta ante asimetrías y la estratificación preserva la estructura salarial y operativa real. |
| **Ingeniería de variables** | Creación de `rango_edad`, `rotacion_binaria`, `salario_por_hora_est`, `ratio_antiguedad_exp` y `riesgo_sobrecarga`. | Habilitan segmentación demográfica, cálculo directo de tasas de rotación, eficiencia salarial y detección temprana de desgaste. |
| **Esquema SQLite** | Modelo normalizado (3FN) con `cat_ciudades`, `cat_departamentos`, `cat_niveles`, tabla `empleados` con restricciones `CHECK` e índices, más vista `vw_empleados_analitica`. | Garantiza integridad referencial y de dominio, optimiza filtros de tablero y facilita consultas directas desde SQL o Python. |
