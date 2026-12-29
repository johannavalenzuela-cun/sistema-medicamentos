# Casos de prueba funcionales

Se ejecutan a mano en las tres plataformas contra la versión publicada (API en Render). Cada caso se marca con **Cumple** o **No cumple** y se guarda una captura en `capturas/` con el nombre del caso y la plataforma, por ejemplo `CF03-web.png`.

Usar una cuenta nueva por plataforma, por ejemplo `prueba.web`, `prueba.pc` y `prueba.cel`.

| ID | Qué se prueba | Pasos | Resultado esperado | Web | Escritorio (.exe) | Celular (.apk) |
|---|---|---|---|---|---|---|
| CF01 | Crear cuenta | Abrir la app, "Crear cuenta", llenar usuario, contraseña de 8 o más caracteres, pregunta y respuesta | Entra al inicio y saluda con el nombre de usuario | Pendiente | Pendiente | Pendiente |
| CF02 | Contraseña incorrecta | Cerrar sesión, entrar con la contraseña mal | Mensaje de error, no entra | Pendiente | Pendiente | Pendiente |
| CF03 | Agregar medicamento | Medicamentos, "+", nombre "Ibuprofeno", dosis "400 mg", guardar | Aparece en la lista | Pendiente | Pendiente | Pendiente |
| CF04 | Medicamento sin nombre | Medicamentos, "+", dejar el nombre vacío, guardar | Mensaje "El nombre del medicamento no puede estar vacío." | Pendiente | Pendiente | Pendiente |
| CF05 | Horario semanal | Editar Ibuprofeno, agregar horario 08:00, frecuencia Semanal, marcar L y J, guardar | El horario muestra L y J | Pendiente | Pendiente | Pendiente |
| CF06 | Cita válida | Citas, "+", título "Control", fecha 2027-01-15, hora 09:30, guardar | Aparece en la lista de citas | Pendiente | Pendiente | Pendiente |
| CF07 | Cita con fecha inválida | Citas, "+", fecha 2027-02-30, guardar | Mensaje con el formato AAAA-MM-DD, no se guarda | Pendiente | Pendiente | Pendiente |
| CF08 | Límite de citas | Crear citas hasta tener 3, intentar una cuarta | Aviso de que llegó al límite de 3 citas | Pendiente | Pendiente | Pendiente |
| CF09 | Perfil | Perfil, nombre "Ana", zona America/Bogota, guardar, volver al inicio | El inicio dice "Hola, Ana" | Pendiente | Pendiente | Pendiente |
| CF10 | Misma base de datos | Crear un medicamento en una plataforma y abrir la misma cuenta en otra | El medicamento aparece en la otra plataforma | Pendiente | Pendiente | Pendiente |
