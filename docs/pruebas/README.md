# Evidencias de pruebas

| Carpeta | Qué contiene |
|---|---|
| `automaticas/` | Salida completa de pytest con la cobertura (`*-pytest.txt`) y el reporte en formato JUnit (`*-junit.xml`) del backend y del frontend |
| `postman/` | Colección de Postman de la API, entornos local y Render, y los reportes de ejecución con Newman |
| `funcionales/` | Casos de prueba funcionales por plataforma (`Casos-prueba-funcionales.docx`) y sus capturas |
| `registro-de-defectos.xlsx` | Registro de los defectos encontrados, con su estado y el PR o issue que los corrigió |

## Resultados

- **Backend:** 109 pruebas, todas pasan, 89 % de cobertura.
- **Frontend:** 19 pruebas, todas pasan, 42 % de cobertura.
- **Postman (API local, código actual):** 35 peticiones y 48 validaciones, todas pasan (`reporte-postman-local.*`).
- **Postman (API de Render, 28/12/2026, antes de desplegar):** 10 de 48 validaciones fallaron porque Render no tenía la última versión (aceptaba fechas, horas, zona horaria y cantidad 0 inválidas). Se registró como defecto de despliegue (`render-antes-de-desplegar.*`).
- **Postman (API de Render, 28/12/2026, después de desplegar):** 35 peticiones y 48 validaciones, todas pasan. El defecto de despliegue quedó corregido (`reporte-postman-render.*`).
- **Funcionales (29/12/2026):** 10 casos en web, escritorio y celular, todos cumplen.
- **Defectos:** 19 registrados durante el desarrollo, 15 corregidos y 4 pendientes.

## Cómo ejecutarlas

```bash
# Pruebas automáticas (desde backend/ o frontend/)
python -m uv run pytest -v

# Postman desde la consola (Newman)
npx -p newman newman run docs/pruebas/postman/health-tracker.postman_collection.json -e docs/pruebas/postman/local.postman_environment.json
```

En Postman: Import, elegir la colección y el entorno, y luego "Run collection".
