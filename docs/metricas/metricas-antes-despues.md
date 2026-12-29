# Métricas antes y después

Se midió el código original ([reory/Health-Tracker-App](https://github.com/reory/Health-Tracker-App)) y el código actual de `develop`, sin contar los archivos de pruebas.

Herramientas: Radon 6.0.1 (tamaño, complejidad y mantenibilidad), Ruff 0.16.1 con las reglas `E4,E7,E9,F,C901,B`, pytest 9 y pytest-cov 7.

| Métrica | Antes (original) | Después (actual) | Herramienta |
|---|---|---|---|
| Archivos de código | 47 | 93 | Radon |
| Líneas de código (SLOC) | 2.520 | 4.327 | Radon |
| KLOC | 2,52 | 4,33 | Radon |
| Complejidad ciclomática promedio | 2,42 | 2,11 | Radon |
| Complejidad máxima de una función | 12 | 18 | Radon |
| Funciones con complejidad mayor a 10 | 2 | 4 | Radon |
| Índice de mantenibilidad promedio (0 a 100) | 83,2 | 79,6 | Radon |
| Archivo con menor mantenibilidad | 55,8 (schedule_repository.py) | 33,6 (api_client/client.py) | Radon |
| Hallazgos de Ruff | 0 | 2 (C901 y B904) | Ruff |
| Pruebas automatizadas | 35 (33 pasan, 2 fallan) | 128 (todas pasan) | pytest |
| Cobertura de pruebas | 41 % | 69,0 % (89 % backend, 42 % frontend) | pytest-cov |
| Contraseñas escritas en el código | 2 | 0 | SonarQube for IDE |

Funciones con complejidad mayor a 10 en la versión actual: `appointments_view` (18), `dashboard_view` (18), `get_due_reminders` (12) y `to_schedule` (11).

Ruff cuenta las funciones internas dentro de la función que las contiene, por eso marca `login_view` con 28. Radon mide cada función por separado.

## Cómo repetir la medición

```bash
pip install radon ruff
radon raw -s backend frontend -e "*/tests/*"
radon cc -s -a backend frontend -e "*/tests/*"
radon mi -s backend frontend -e "*/tests/*"
ruff check --isolated --select E4,E7,E9,F,C901,B backend frontend --exclude tests
```
