# Registro de Hallazgos, Reglas Críticas y Riesgos (`qa-api-sql-validation-suite`)

Este documento registra defectos detectados durante la construcción de la suite y validaciones críticas de negocio/datos auditadas en el proyecto.

| ID | Título | Severidad | Estado | Descripción y Resolución |
| :--- | :--- | :--- | :--- | :--- |
| `QA-API-001` | Validación de duplicados en Newman dependía de `{{$timestamp}}` | Media | Resuelto | Al usar `{{$timestamp}}` por separado en dos requests consecutivos, si la ejecución cruzaba de segundo no se disparaba `409 Conflict`. Se implementó un `pre-request` script en **Create Customer** que guarda `customer_email` en el entorno y se reutiliza en **Duplicate Customer Returns 409**. |
| `QA-API-002` | Riesgo de registros huérfanos si `POST /orders` fallaba por cliente inexistente | Alta | Mitigado / Verificado | Se añadió verificación previa de existencia en `customers` (retornando `404 Not Found`) y `PRAGMA foreign_keys = ON` en SQLite. Cubierto por `test_no_orphan_orders_after_failed_create`. |
| `QA-API-003` | Inconsistencia de mayúsculas/minúsculas en correos de clientes | Baja | Mitigado / Verificado | La API normaliza correos con `.strip().lower()` antes de insertar en SQLite. Cubierto por `test_create_customer_contract_and_duplicate_conflict`. |
| `QA-API-004` | Warning de deprecación de Node.js 20 en GitHub Actions | Baja | Resuelto | El workflow inicial (`checkout@v4`, `setup-python@v5`, `setup-node@v4`, `upload-artifact@v4/v5`) arrojaba advertencias en Annotations. Se actualizaron las acciones a `checkout@v5`, `setup-python@v6`, `setup-node@v5` y `upload-artifact@v6`, logrando ejecución limpia sin warnings. |

## Plantilla para nuevos hallazgos (formato tipo Jira)
- **ID:** `QA-API-XXX`
- **Endpoint / Tabla:** `POST /orders` / `orders`
- **Severidad / Prioridad:** Alta / Media / Baja
- **Pasos para reproducir:** Request exacto (`method`, `url`, `body`).
- **Resultado esperado vs. obtenido:** Código HTTP, payload o estado SQL esperado frente al real.
- **Evidencia:** Captura de `report.html` o `artifacts/newman-report.html`.
