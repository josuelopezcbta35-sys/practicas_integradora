-- ============================================================================
-- Esquema Relacional: Analítica de Fuerza Laboral (SQLite)
-- Tema 4: Diseño de esquema, carga y consultas básicas en base de datos
-- ============================================================================

PRAGMA foreign_keys = ON;

-- Limpieza previa para ejecución idempotente
DROP VIEW IF EXISTS vw_empleados_analitica;
DROP TABLE IF EXISTS empleados;
DROP TABLE IF EXISTS cat_ciudades;
DROP TABLE IF EXISTS cat_departamentos;
DROP TABLE IF EXISTS cat_niveles;

-- ----------------------------------------------------------------------------
-- Tablas de catálogo (normalización 3FN)
-- ----------------------------------------------------------------------------
CREATE TABLE cat_ciudades (
    id_ciudad INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre_ciudad TEXT NOT NULL UNIQUE
);

CREATE TABLE cat_departamentos (
    id_departamento INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre_departamento TEXT NOT NULL UNIQUE
);

CREATE TABLE cat_niveles (
    id_nivel INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre_nivel TEXT NOT NULL UNIQUE,
    orden_jerarquico INTEGER NOT NULL UNIQUE CHECK (orden_jerarquico >= 1)
);

-- ----------------------------------------------------------------------------
-- Tabla principal de hechos / empleados limpia
-- ----------------------------------------------------------------------------
CREATE TABLE empleados (
    id_empleado TEXT PRIMARY KEY,
    id_ciudad INTEGER NOT NULL,
    id_departamento INTEGER NOT NULL,
    id_nivel INTEGER NOT NULL,
    edad INTEGER NOT NULL CHECK (edad BETWEEN 18 AND 70),
    rango_edad TEXT NOT NULL,
    experiencia_anios REAL NOT NULL CHECK (experiencia_anios >= 0 AND experiencia_anios <= 45),
    antiguedad_empresa_anios REAL NOT NULL CHECK (antiguedad_empresa_anios >= 0),
    fecha_ingreso TEXT NOT NULL,
    modalidad TEXT NOT NULL CHECK (modalidad IN ('Presencial', 'Híbrido', 'Remoto')),
    salario_mensual_mxn REAL NOT NULL CHECK (salario_mensual_mxn > 0),
    horas_semanales INTEGER NOT NULL CHECK (horas_semanales BETWEEN 20 AND 75),
    evaluacion_desempeno REAL NOT NULL CHECK (evaluacion_desempeno BETWEEN 1.0 AND 5.0),
    satisfaccion_laboral REAL NOT NULL CHECK (satisfaccion_laboral BETWEEN 1.0 AND 10.0),
    capacitaciones_anuales INTEGER NOT NULL CHECK (capacitaciones_anuales >= 0),
    rotacion TEXT NOT NULL CHECK (rotacion IN ('Sí', 'No')),
    -- Variables derivadas
    rotacion_binaria INTEGER NOT NULL CHECK (rotacion_binaria IN (0, 1)),
    salario_por_hora_est REAL NOT NULL CHECK (salario_por_hora_est > 0),
    ratio_antiguedad_exp REAL NOT NULL CHECK (ratio_antiguedad_exp BETWEEN 0.0 AND 1.0),
    riesgo_sobrecarga INTEGER NOT NULL CHECK (riesgo_sobrecarga IN (0, 1)),
    FOREIGN KEY (id_ciudad) REFERENCES cat_ciudades(id_ciudad),
    FOREIGN KEY (id_departamento) REFERENCES cat_departamentos(id_departamento),
    FOREIGN KEY (id_nivel) REFERENCES cat_niveles(id_nivel)
);

-- ----------------------------------------------------------------------------
-- Índices para acelerar consultas analíticas y filtros de tablero
-- ----------------------------------------------------------------------------
CREATE INDEX idx_empleados_ciudad ON empleados(id_ciudad);
CREATE INDEX idx_empleados_departamento ON empleados(id_departamento);
CREATE INDEX idx_empleados_nivel ON empleados(id_nivel);
CREATE INDEX idx_empleados_modalidad ON empleados(modalidad);
CREATE INDEX idx_empleados_rotacion ON empleados(rotacion_binaria);
CREATE INDEX idx_empleados_fecha_ingreso ON empleados(fecha_ingreso);

-- ----------------------------------------------------------------------------
-- Vista analítica desnormalizada para consumo directo en BI / Python
-- ----------------------------------------------------------------------------
CREATE VIEW vw_empleados_analitica AS
SELECT
    e.id_empleado,
    c.nombre_ciudad AS ciudad,
    d.nombre_departamento AS departamento,
    n.nombre_nivel AS nivel_puesto,
    n.orden_jerarquico,
    e.edad,
    e.rango_edad,
    e.experiencia_anios,
    e.antiguedad_empresa_anios,
    e.fecha_ingreso,
    e.modalidad,
    e.salario_mensual_mxn,
    e.horas_semanales,
    e.evaluacion_desempeno,
    e.satisfaccion_laboral,
    e.capacitaciones_anuales,
    e.rotacion,
    e.rotacion_binaria,
    e.salario_por_hora_est,
    e.ratio_antiguedad_exp,
    e.riesgo_sobrecarga
FROM empleados e
JOIN cat_ciudades c ON e.id_ciudad = c.id_ciudad
JOIN cat_departamentos d ON e.id_departamento = d.id_departamento
JOIN cat_niveles n ON e.id_nivel = n.id_nivel;
