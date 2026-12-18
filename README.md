# qa-api-sql-validation-suite

![CI - API Contracts & SQLite Integrity](https://github.com/ashley-toloza/qa-api-sql-validation-suite/actions/workflows/ci.yml/badge.svg)

Suite profesional de **QA Automation para Backend y Datos** construida con **Python, Pytest, Requests, JSON Schema, SQLite (`sqlite3` nativo) y Postman/Newman**, con integración continua en **GitHub Actions**.

El repositorio incluye un micro-servicio ligero bajo prueba (`sut_app/` en FastAPI + SQLite) que se levanta automáticamente durante la ejecución de los tests, permitiendo validar no solo códigos HTTP y contratos JSON, sino también **persistencia real e integridad referencial directamente en base de datos SQL**.

---

## Arquitectura de Pruebas (`API -> SQLite`)

1. **Pytest** inicia `sut_app/main.py` en un puerto local libre y crea una base SQLite aislada para la sesión.
2. Las pruebas envían peticiones HTTP reales (`GET`, `POST`) y validan:
   * Códigos de estado (`200`, `201`, `404`, `409`, `422`).
   * Esquema JSON estricto (`schemas/order_schema.json`).
   * Latencia (**SLA < 500 ms**).
3. Las pruebas de integridad consultan **SQLite directamente** (`sqlite3`) para confirmar persistencia exacta, llaves foráneas y ausencia de registros huérfanos.
4. **Newman** ejecuta la colección de Postman (`postman/orders_api.postman_collection.json`) contra el mismo SUT y exporta un dashboard HTML con `newman-reporter-htmlextra`.

---

## Estructura del Repositorio

```text
qa-api-sql-validation-suite/
├── .github/
│   └── workflows/
│       └── ci.yml                             # Pipeline CI/CD: Pytest + Newman + subida de reportes HTML
├── docs/
│   ├── API_TEST_PLAN.md                       # Estrategia de pruebas, alcance y criterios de salida
│   └── API_DEFECTS_LOG.md                     # Registro de hallazgos y mitigaciones
├── postman/
│   ├── orders_api.postman_collection.json     # Colección con scripts prerequest y assertions JS
│   └── local.postman_environment.json         # Variables de entorno locales
├── schemas/
│   └── order_schema.json                      # Contrato JSON Schema para respuestas de órdenes
├── sut_app/
│   ├── __init__.py
│   ├── database.py                            # Esquema SQLite y helpers de consulta directa
│   └── main.py                                # API REST ligera (FastAPI)
├── tests/
│   ├── __init__.py
│   ├── conftest.py                            # Fixtures aisladas (puerto libre + SQLite temporal)
│   ├── test_api_contracts.py                  # Validación HTTP, JSON Schema y SLA (< 500 ms)
│   ├── test_api_negative.py                   # Pruebas negativas, bordes y payloads inválidos
│   └── test_db_integrity.py                   # Verificación cruzada API -> SQLite
├── .gitignore
├── pytest.ini
├── requirements.txt
└── README.md
```

---

## Ejecución Local

### 1. Clonar y crear entorno virtual

```bash
git clone https://github.com/ashley-toloza/qa-api-sql-validation-suite.git
cd qa-api-sql-validation-suite
python -m venv .venv
```

Activar el entorno virtual:

* **Windows PowerShell:** `.\.venv\Scripts\Activate.ps1`
* **Linux / macOS / Git Bash:** `source .venv/bin/activate`

Instalar dependencias:

```bash
pip install -r requirements.txt
```

### 2. Ejecutar suite Pytest (API + SQLite)

```bash
pytest
```

Esto genera automáticamente el reporte HTML autocontenido en `report.html`.

### 3. Ejecutar colección Postman con Newman (opcional en local)

Requiere Node.js y Newman instalados:

```bash
npm install -g newman newman-reporter-htmlextra
uvicorn sut_app.main:app --host 127.0.0.1 --port 8000
```

En otra terminal:

```bash
newman run postman/orders_api.postman_collection.json \
  -e postman/local.postman_environment.json \
  --reporters cli,htmlextra \
  --reporter-htmlextra-export artifacts/newman-report.html
```

---

## Reportes en CI/CD

Cada `push` o `pull_request` ejecuta `.github/workflows/ci.yml` y publica el artefacto descargable **`qa-api-reports`**, que contiene:

* `report.html` (reporte de `pytest-html`).
* `artifacts/newman-report.html` (dashboard de `newman-reporter-htmlextra`).

---

## Uso de IA Generativa en QA

Durante el diseño del proyecto se utilizaron asistentes de IA generativa como copiloto de ingeniería para:

* Diseñar escenarios negativos y de borde (`404`, `409`, `422` y JSON malformado).
* Estructurar contratos JSON Schema y assertions deterministas en Postman (`pre-request` script para evitar falsos negativos en pruebas de duplicados).
* Documentar el plan de pruebas y el registro de hallazgos con trazabilidad profesional.

---

## Autor

**Ashley Toloza** — QA Automation / Software Testing
