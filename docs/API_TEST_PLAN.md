# Plan de Pruebas de API REST e Integridad SQL (`qa-api-sql-validation-suite`)

## 1. Objetivo
Validar de forma automatizada que la API de Gestión de Clientes y Órdenes cumpla con:
- Códigos de estado HTTP esperados según contrato REST (`200`, `201`, `404`, `409`, `422`).
- Estructura estricta de payloads JSON mediante **JSON Schema**.
- Acuerdos de nivel de servicio de latencia (**SLA < 500 ms**).
- Integridad referencial y persistencia real en **SQLite** mediante consultas SQL directas (`sqlite3` nativo de Python).

## 2. Alcance

### En alcance
- Endpoint de salud (`GET /health`).
- Creación de clientes (`POST /customers`), incluyendo normalización de correo y rechazo de duplicados (`409 Conflict`).
- Creación y consulta de órdenes (`POST /orders`, `GET /orders/{order_id}`).
- Pruebas negativas y de borde: IDs inexistentes, montos cero o negativos, tipos inválidos, campos faltantes y JSON malformado.
- Verificación cruzada `API -> SQLite` para confirmar persistencia exacta, llaves foráneas y ausencia de registros huérfanos.
- Ejecución dual en CI/CD: **Pytest** (`pytest-html`) y **Postman/Newman** (`htmlextra`).

### Fuera de alcance
- Pruebas de carga o estrés concurrente (p. ej. k6 / Locust).
- Autenticación JWT / OAuth2 (el SUT está diseñado como micro-servicio ligero de aprendizaje y portafolio).
- Pruebas de interfaz gráfica web (cubiertas en el Proyecto 1).

## 3. Estrategia de Pruebas
| Capa / Tipo | Herramienta | Criterio de Éxito |
| :--- | :--- | :--- |
| Contratos y SLA | `pytest`, `requests`, `jsonschema` | Respuesta válida contra `schemas/order_schema.json` y tiempo `< 0.5 s`. |
| Negativas / Borde | `pytest.mark.parametrize` | Códigos `404` / `409` / `422` según regla de negocio. |
| Integridad de Datos | `sqlite3` (nativo de Python) | Registro persistido coincide con el payload HTTP; `IntegrityError` ante duplicados. |
| Colección API | Postman + Newman (`htmlextra`) | 5 requests y 11 assertions en verde en ejecución automatizada. |
| Integración Continua | GitHub Actions (`ci.yml`) | Pipeline en verde en cada `push` / `pull_request` con artefactos HTML descargables. |

## 4. Aislamiento de Datos y Entorno
- Durante la ejecución con **Pytest**, `tests/conftest.py` levanta el servidor FastAPI en un puerto libre y crea una base SQLite temporal mediante `tmp_path_factory`, eliminándola al finalizar la sesión.
- Durante la ejecución con **Newman** en CI, se usa `/tmp/newman_sut.sqlite3` y se detiene el proceso `uvicorn` al terminar el run.
- Esto garantiza repetibilidad entre ejecuciones locales y runners de GitHub Actions.

## 5. Criterios de Entrada y Salida
- **Entrada:** Dependencias de `requirements.txt` instaladas y colección Postman sincronizada con el entorno local.
- **Salida:** 100 % de pruebas en estado `PASSED` en Pytest y Newman, cero errores de esquema y artefactos HTML generados en CI (`qa-api-reports`).

## 6. Riesgos y Mitigaciones
- **Datos residuales entre ejecuciones:** Mitigado usando bases SQLite temporales por sesión.
- **Inestabilidad en validación de duplicados en Newman:** Mitigado generando `customer_email` en un `pre-request` script determinista y reutilizándolo en la petición de conflicto (`409`).
- **Cambios de runtime en GitHub Actions:** Mitigado usando versiones actuales de las actions oficiales compatibles con Node.js 24.
