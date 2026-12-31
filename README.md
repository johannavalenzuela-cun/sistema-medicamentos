# Health Tracker: versión cliente/servidor (ACA Calidad de Software, CUN)

> Proyecto derivado de [reory/Health-Tracker-App](https://github.com/reory/Health-Tracker-App)
> (© Roy Peters, licencia MIT, ver `LICENSE`). La documentación original se conserva más abajo.

## Versión publicada

| Qué | Dónde |
|---|---|
| App web | https://sistema-medicamentos-1.onrender.com/ |
| API | https://sistema-medicamentos-e6v1.onrender.com/ |
| Documentación de la API (Swagger) | https://sistema-medicamentos-e6v1.onrender.com/docs |
| Escritorio (.exe) y celular (.apk) | [Releases](https://github.com/johannavalenzuela-cun/sistema-medicamentos/releases) |
| Video de sustentación | [Google Drive](https://drive.google.com/file/d/1Or_bZmr4krEz53DOUOAsLImOfe6PuSc7/view?usp=sharing) |

**Cuentas de prueba:**

| Rol | Usuario | Contraseña | Qué puede hacer |
|---|---|---|---|
| Usuario normal | `usuario_test` | `usuario_test` | Todo, con un límite de 3 citas |
| Usuario pro | `usuario_admin` | `usuario_admin` | Todo, sin límite de citas |

También se puede crear una cuenta nueva desde la app (queda como usuario normal).

Los servicios están en el plan gratuito de Render: si nadie los usa por un rato se apagan, y la primera vez pueden tardar cerca de un minuto en responder.

## Equipo

| Integrante | GitHub | Rol | Qué hizo |
|---|---|---|---|
| Maritza Johanna Valenzuela Suárez | [@johannavalenzuela-cun](https://github.com/johannavalenzuela-cun) | Desarrollo | Repositorio y flujo de ramas, separación en backend y frontend, migración a PostgreSQL, API REST, web, login con contraseñas cifradas, validaciones, diseño de la interfaz y diagramas UML |
| Julián David Anturi Duque | [@JulianAnturi](https://github.com/JulianAnturi) | Despliegue | Modelo entidad-relación de la base de datos y su publicación en dbdocs, roles de usuario (normal y pro, con límite de citas), despliegue de la API y la base de datos en Render con HTTPS, CORS y variables secretas, publicación de la web en un servidor siempre encendido, generación del .exe y del .apk y sus pruebas contra la API en la nube, integración de las tres plataformas sobre la misma base de datos y publicación de las releases en GitHub |
| Alexander Osorio | [@alexanderona-jpg](https://github.com/alexanderona-jpg) | Pruebas | Medición del código original, pruebas unitarias, colección de Postman, casos de prueba funcionales, registro de defectos y métricas de producto |
| Alexander Enrique Orozco Sanjuanelo | [@Alexorozco-U](https://github.com/Alexorozco-U) | Documentación | Requisitos funcionales y no funcionales, documento final en formato IEEE (anteproyecto, normas ISO, reporte métrico, evidencias y conclusiones) y referencias |

## Estructura

```
backend/    API REST con FastAPI + PostgreSQL (SQLAlchemy 2)
  main.py         arranque de la API y manejo de errores
  config.py       configuración (lee backend/.env)
  api/            rutas HTTP y esquemas JSON (Pydantic)
  data/           tablas de PostgreSQL y repositorios
  models/         modelos de dominio (dataclasses)
  validators/     reglas de validación
  services/       lógica de horarios, recordatorios y autenticación
  tests/          pruebas unitarias y de la API
frontend/   App Flet (escritorio / web / móvil) que consume la API
  main.py         arranque de la app
  api_client/     cliente HTTP (mismos métodos que los antiguos repositorios)
  screens/        pantallas
  ui/             diseño: colores, íconos, componentes y navegación adaptable
  assets/fonts/   fuentes Inter, Plus Jakarta Sans (OFL) y Bootstrap Icons (MIT)
  services/       notificaciones y consulta periódica de recordatorios
  models/         copia de los modelos de dominio
  tests/          pruebas del cliente HTTP
```

## Puesta en marcha

Requisitos: Python 3.12, [uv](https://docs.astral.sh/uv/) y PostgreSQL (probado con la versión 18, instalado como servicio de Windows; no se usa Docker).

Todos los comandos son para **Git Bash** y se ejecutan desde la carpeta raíz del proyecto (`Health-Tracker-App`).

### Preparación (una sola vez)

```bash
# 1. Crear el usuario y las bases de datos (pide la contraseña del usuario postgres)
cd backend
"/c/Program Files/PostgreSQL/18/bin/psql.exe" -U postgres -f scripts/crear_bd.sql

# 2. Configuración e instalación del backend
cp .env.example .env
python -m uv sync
cd ..

# 3. Configuración e instalación del frontend
cd frontend
cp .env.example .env
python -m uv sync
cd ..
```

Se crean el usuario `health_app` y las bases `health_tracker` (la de la app) y `health_tracker_test` (solo para pruebas). Las tablas se crean solas cuando arranca la API.

### Uso diario

La API siempre debe estar encendida primero. Cada parte va en **su propia terminal** y se detiene con `Ctrl+C`.

La API se levanta en el puerto **8001**. El 8000 se deja libre porque lo suelen usar otros proyectos (otra API con uvicorn, por ejemplo) y, si está ocupado, la app termina hablando con la API equivocada. Los dos frontends reciben la dirección de la API en la variable `HEALTH_API_URL`, que se guarda en `frontend/.env` (copiado de `frontend/.env.example`).

**Terminal 1: backend (API)**
```bash
cd backend
python -m uv run uvicorn main:app --reload --port 8001
```
La API queda en http://127.0.0.1:8001 y su documentación en http://127.0.0.1:8001/docs. Está lista cuando aparece `Application startup complete`.

**Terminal 2: frontend de escritorio**
```bash
cd frontend
HEALTH_API_URL=http://127.0.0.1:8001 python -m uv run python main.py
```

**Terminal 3: frontend web**
```bash
cd frontend
HEALTH_API_URL=http://127.0.0.1:8001 FLET_FORCE_WEB_SERVER=true FLET_SERVER_PORT=8550 python -m uv run python main.py
```
Abrir http://localhost:8550 en el navegador. La terminal se queda sin mostrar nada: eso es normal, el servidor web está corriendo.

Escritorio y web pueden estar abiertos al mismo tiempo: los dos usan la misma API y ven los mismos datos.

### Cuentas de usuario

Al abrir la app aparece la pantalla de acceso, con tres opciones en el mismo lugar:

- **Ingresar** con usuario y contraseña.
- **Crear cuenta**: se elige un usuario, una contraseña (mínimo 8 caracteres) y una pregunta de seguridad con su respuesta.
- **¿Olvidaste tu contraseña?**: se responde la pregunta de seguridad y se define ahí mismo la nueva contraseña. No se envía ningún correo.

Cada cuenta solo ve sus propios medicamentos, horarios, citas y perfil. La sesión se cierra desde **Perfil → Cerrar sesión**, y también al cerrar la app.

Cómo se protege:

- La contraseña y la respuesta de seguridad se guardan como **hash Argon2** (no se pueden leer ni revertir, ni siquiera desde la base de datos).
- Tras 5 intentos fallidos de contraseña o de respuesta, la cuenta se bloquea 15 minutos.
- Al ingresar, la API entrega un token firmado (JWT) que dura 12 horas; la app lo envía en cada petición. La clave de firma es `SECRET_KEY` en `backend/.env`.

**Si ya tenías la base de datos creada antes de este cambio**, hay que actualizarla una vez (borra los datos de desarrollo anteriores, que no tenían dueño):

```bash
cd backend
"/c/Program Files/PostgreSQL/18/bin/psql.exe" -U health_app -d health_tracker -f scripts/migrar_autenticacion.sql
```

**Si ya tenías la base de datos creada antes de los roles** (usuario normal y usuario pro), hay que agregar la columna `role` una vez. Este script no borra datos y se puede ejecutar más de una vez:

```bash
cd backend
"/c/Program Files/PostgreSQL/18/bin/psql.exe" -U health_app -d health_tracker -f scripts/agregar_rol_users.sql
```

### Si algo falla
- **Error 500 o pantalla en blanco justo después de ingresar, tras actualizar el código:** falta actualizar la base de datos (ver el final de "Cuentas de usuario").
- **"No se pudo conectar con el servidor" con la API apagada:** encenderla (terminal 1) y presionar **Reintentar**.
- **"No se pudo conectar con el servidor" con la API encendida:** el frontend está apuntando a otro puerto. Revisar que `HEALTH_API_URL` (en `frontend/.env` o en el comando) tenga el mismo puerto de la terminal 1. Sin esa variable el frontend busca la API en `http://127.0.0.1:8001`. Para confirmar qué API responde, abrir http://127.0.0.1:8001/docs: deben aparecer las rutas `/medications` y `/appointments`.
- **"error while attempting to bind on address" o "solo se permite un uso de cada dirección":** ese puerto ya está ocupado, normalmente por otra copia de la API o de la web que quedó abierta. Cerrarla con `Ctrl+C` en su terminal, o usar otro puerto (`--port 8002` en la API y el mismo número en `HEALTH_API_URL`, o `FLET_SERVER_PORT=8551` en la web).

## Pruebas

```bash
(cd backend  && python -m uv run pytest)   # las pruebas de la API usan health_tracker_test
(cd frontend && python -m uv run pytest)

# Postman desde la consola (Newman)
npx -p newman newman run docs/pruebas/postman/health-tracker.postman_collection.json -e docs/pruebas/postman/local.postman_environment.json
```

En Postman: Import, elegir la colección y el entorno, y luego "Run collection".

### Evidencias de pruebas

Están en [`docs/pruebas/`](docs/pruebas/):

| Carpeta o archivo | Qué contiene |
|---|---|
| `automaticas/` | Salida completa de pytest con la cobertura (`*-pytest.txt`) y el reporte en formato JUnit (`*-junit.xml`) del backend y del frontend |
| `postman/` | Colección de Postman de la API, entornos local y Render, y los reportes de ejecución con Newman |
| `funcionales/` | Casos de prueba funcionales por plataforma (`Casos-prueba-funcionales.docx`) y sus capturas |
| `registro-de-defectos.xlsx` | Registro de los defectos encontrados, con su estado y el PR o issue que los corrigió |

### Resultados

- **Backend:** 109 pruebas, todas pasan, 89 % de cobertura.
- **Frontend:** 19 pruebas, todas pasan, 42 % de cobertura.
- **Postman (API local, código actual):** 35 peticiones y 48 validaciones, todas pasan (`reporte-postman-local.*`).
- **Postman (API de Render, 28/12/2026, antes de desplegar):** 10 de 48 validaciones fallaron porque Render no tenía la última versión (aceptaba fechas, horas, zona horaria y cantidad 0 inválidas). Se registró como defecto de despliegue (`render-antes-de-desplegar.*`).
- **Postman (API de Render, 28/12/2026, después de desplegar):** 35 peticiones y 48 validaciones, todas pasan. El defecto de despliegue quedó corregido (`reporte-postman-render.*`).
- **Funcionales (29/12/2026):** 10 casos en web, escritorio y celular, todos cumplen.
- **Defectos:** 19 registrados durante el desarrollo, 15 corregidos y 4 pendientes.

## Documentación

La documentación del proyecto está en la carpeta [`docs/`](docs/):

- [`docs/ACA_ Calidad Software _ Informe IEEE.pdf`](<docs/ACA_ Calidad Software _ Informe IEEE.pdf>): documento final del proyecto en formato IEEE.
- [`docs/Requisitos funcionales y no funcionales.docx`](<docs/Requisitos funcionales y no funcionales.docx>): requisitos del sistema y su estado.
- [`docs/uml/`](docs/uml/): diagramas UML en draw.io (arquitectura, casos de uso, clases, componentes, despliegue y secuencia).
- [`docs/bd/`](docs/bd/): modelo de la base de datos en PDF. También se puede ver en [dbdocs](https://dbdocs.io/julian-david-anturi-duque/health-tracker-db?view=table_structure).
- [`docs/pruebas/`](docs/pruebas/): evidencias de pruebas y registro de defectos (ver [Pruebas](#pruebas)).
- [`docs/metricas/`](docs/metricas/): métricas antes y después con Radon, Ruff y pytest-cov.
- [`docs/gestión/`](docs/gestión/): hoja de tareas del equipo.

Video de sustentación: [ver en Google Drive](https://drive.google.com/file/d/1Or_bZmr4krEz53DOUOAsLImOfe6PuSc7/view?usp=sharing).

---

# Documentación original (traducida)

> Esta sección es la documentación del proyecto original de Roy Peters, traducida al español.
> Describe la versión original: una sola aplicación de escritorio con base de datos SQLite local.
> Para la versión actual (backend + frontend), ver las secciones anteriores.

# 🏥 Health Tracker App

![Python](https://img.shields.io/badge/Python-3.12-blue)
![Platform](https://img.shields.io/badge/Platform-Flet-orange)
![License](https://img.shields.io/badge/License-MIT-green)
![Last Commit](https://img.shields.io/github/last-commit/reory/Health-Tracker-App?cacheSeconds=60)
![Repo Size](https://img.shields.io/github/repo-size/reory/Health-Tracker-App?cacheSeconds=60)

Una aplicación moderna y modular para el seguimiento de la salud, construida con Python y Flet.
Está diseñada para gestionar medicamentos, recordatorios, horarios, citas y datos de salud del usuario.
La arquitectura sigue una separación clara de responsabilidades con repositorios, validadores, servicios y un planificador en segundo plano.

---

## 📑 Contenido

- [¿Por qué se creó?](#-por-qué-se-creó)
- [Funcionalidades](#-funcionalidades)
- [Capturas de pantalla](#-capturas-de-pantalla)
- [Arquitectura general](#️-arquitectura-general)
- [Estructura del proyecto](#-estructura-del-proyecto)
- [Instalación](#-instalación)
- [Ejecutar la app](#-ejecutar-la-app)
- [Pruebas](#-ejecutar-las-pruebas)
- [Funcionalidades futuras](#️-funcionalidades-futuras)
- [Contribuciones](#-contribuciones)
- [Autor](#-autor--roy-peters)

---

## 🧠 ¿Por qué se creó?

### 🕵🏼 El problema

Gestionar medicamentos, citas y rutinas diarias de salud
puede volverse difícil cuando la información está dispersa
entre calendarios, cuadernos, hojas de cálculo y apps de recordatorios.

Olvidar dosis o citas puede tener
consecuencias graves.

### ✅ La solución

Health Tracker ofrece una sola aplicación de escritorio
para gestionar medicamentos, horarios, citas,
recordatorios y registros de salud.

La aplicación combina recordatorios automáticos,
validación de datos y análisis para ayudar a los usuarios
a mantenerse organizados e informados.

---

## ⭐ Funcionalidades

### 💊 Gestión de medicamentos
- Agregar, editar y ver medicamentos
- Seguimiento de la dosis
- Notas e indicadores de estado

### ⏰ Horarios y recordatorios
- Horarios diarios y semanales
- Anticipación personalizada de los recordatorios
- Generación automática de eventos de recordatorio
- Planificador en un hilo en segundo plano
- Notificaciones en la interfaz con los SnackBars de Flet

### 📅 Citas
- Crear y gestionar citas
- Notas, lugar, fecha y hora

### 📈 Registro de tomas
- Registrar cuándo se tomó el medicamento
- Validación para asegurar la integridad de los datos

### 👤 Perfil de usuario
- Información básica del usuario
- Pantalla de perfil editable

### ⚙️ Configuración
- Activar o desactivar notificaciones
- Preferencias de la app

---

## 📸 Capturas de pantalla

> Las capturas son de la versión original, con la interfaz en inglés.

<details>
	<summary></summary>

## Inicio
![Inicio](screenshots/dashboard.png)

## Citas
![Citas](screenshots/appointments_screen.png)

## Agregar cita
![Agregar cita](screenshots/add_appointment_screen.png)

## Editar cita
![Editar cita](screenshots/edit_appointment_screen.png)

## Medicamentos
![Medicamentos](screenshots/edit_medication_screen.png)

## Horarios
![Horarios](screenshots/edit_schedulescreen.png)

## Configuración
![Configuración](screenshots/settings_screen.png)

## Modo oscuro
![Modo oscuro](screenshots/settingsdarkmode.png)

## Perfil de usuario
![Perfil de usuario](screenshots/userprofilescreenupdated.png)

## Panel de análisis
![Panel de análisis](screenshots/analyticsdashboard.png)

</details>

---

## 🏗️ Arquitectura general

<details>
	<summary>haz clic aquí</summary>

El proyecto está organizado en capas claras y fáciles de mantener.

## 🎨 Capa de interfaz (vistas de Flet)
- Pantallas de medicamentos, citas, horarios, inicio, configuración y más

## 📦 TypedPage
- Una subclase personalizada de `ft.Page` que funciona como contenedor de dependencias

## 🗄 Repositorios
- Se encargan de todas las interacciones con la base de datos

## 🛡 Validadores
- Aseguran la integridad de los datos antes de guardarlos

## 🔧 Servicios
- Lógica de negocio de horarios, recordatorios, notificaciones y registro de tomas

## 🧮 ScheduleEngine
- Convierte los horarios en eventos con fecha y hora reales

## 🕒 SchedulerService
- Hilo en segundo plano que revisa cada minuto si hay recordatorios pendientes

</details>

---

## 📂 Estructura del proyecto

<details>
	<summary>haz clic aquí</summary>

```plaintext
health_app/
│
├── data/
├── models/
├── screens/
├── services/
├── validators/
├── ui_types/
├── main.py
└── README.md
```

</details>

---

## 🚀 Instalación

### Clonar el repositorio

```bash
git clone https://github.com/reory/Health-Tracker-App.git
cd Health_Tracker_App
```

### Instalar UV

```bash
pip install uv
```

### Crear el entorno e instalar las dependencias

```bash
uv sync
```

### Activar el entorno virtual

```bash
# windows
.venv\Scripts\activate

# mac/linux
source .venv/bin/activate
```

---

## 🧑🏽‍💻 Ejecutar la app

```bash
uv run python main.py
```

---

## 🧪 Ejecutar las pruebas

```bash
uv run pytest
```

---

## 🛣️ Funcionalidades futuras

- [ ] Generación de datos de demostración realistas (Faker)
- [ ] Personalización del tema (paletas de colores)
- [ ] Gráficas del historial de tomas
- [ ] Integración de análisis con Matplotlib y NumPy
- [ ] Exportar e importar datos (JSON o CSV)
- [ ] Recordatorios para reabastecer medicamentos
- [ ] Perfiles para varios usuarios
- [ ] Sincronización en la nube o copia de seguridad en línea opcional

---

## 🤝 Contribuciones

Las contribuciones siempre son bienvenidas.

---

## 👤 Autor: Roy Peters
Disfruta diseñar aplicaciones en Python limpias y fáciles de mantener, con claridad y propósito para todos. [Haz clic aquí para ver sus datos de contacto 😁](https://www.linkedin.com/in/roy-p-74980b382/)
