Registro inicial de auditoría de calidad – Health Tracker
Fecha: 27 de diciembre de 2026
Actividad: Revisión estática del código fuente.
Hallazgo 1. Generación de horarios semanales
Módulo: Programación de medicamentos.
Archivo: backend/services/schedule_engine.py
Descripción: La generación de eventos de dosis no considera la frecuencia semanal ni los días seleccionados por el usuario.
Estado: Registrado, pendiente de validación.
Seguimiento: GitHub Issue 8 #[7317955159].
Link: https://github.com/johannavalenzuela-cun/sistema-medicamentos/issues/8#issue-7317955159
Hallazgo 2. Clave JWT predeterminada
Módulo: Configuración / Autenticación.
Archivo: backend/config.py
Descripción: Se identifica una clave JWT predeterminada en la configuración del backend.
Estado: Registrado, pendiente de validación.
Seguimiento: GitHub Issue 9 #[7318096816].
Link: https://github.com/johannavalenzuela-cun/sistema-medicamentos/issues/9#issue-7318096816 

