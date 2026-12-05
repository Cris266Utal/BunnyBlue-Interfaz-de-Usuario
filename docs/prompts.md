# Prompts y uso de IA (método RECETA: Rol, Escenario, Contenido, Estilo, Tarea, Ajustes)

**Herramienta:** Claude (Anthropic), en claude.ai. **IDE:** VS Code. **Control de versiones:** Git/GitHub. **Pruebas:** Playwright + Chromium.

> **Nota de transparencia:** los prompts de este archivo se redactaron en formato RECETA a partir de los requerimientos (RIU) de cada hito y del trabajo realizado. No son transcripciones literales de las conversaciones con Claude. Como referencia del método, los diez prompts RECETA de la Evaluación 2 (diseño en Figma) están en el Anexo 1 del informe de interfaces V6.9.

---

## S1-01 · Plantilla común, login y perfiles (RIU 1, 2, 3, 8, 9, 10) — Hito 2

**Rol:** Eres un desarrollador frontend senior, experto en HTML5 semántico, CSS3 y JavaScript sin frameworks.

**Escenario:** Trabajas en BunnyBlue, un sistema interno de gestión de pedidos de una cadena de supermercados, con dos perfiles: `user` y `admin`. Partes de los mockups de la Evaluación 2 y de los requerimientos RIU 1, 2, 3, 8, 9 y 10.

**Contenido:**
- HEAD con logo arriba a la izquierda, barra de menú (primera opción «Home») y botón «Cerrar sesión» siempre visible arriba a la derecha; FOOT con los mismos enlaces, copyright y redes sociales. HEAD y FOOT idénticos en todas las vistas; solo cambia el BODY.
- Login con Usuario, Contraseña y botón Ingresar. Modales para campos vacíos, usuario inexistente, contraseña incorrecta (con intentos restantes) y cuenta bloqueada al 3.er intento fallido.
- Tras ingresar: dashboard «Bienvenido/a, NOMBRE» y menú según perfil (`admin`: Home, Productos, Procesamiento de Pedido; `user`: Home, Pedidos, Pedido Ingresado).
- Un perfil no puede acceder a las vistas del otro, ni escribiendo la URL.

**Estilo:** Código comentado en español, nombres claros, HTML semántico (header, nav, main, section, footer) y textos en español de Chile.

**Tarea:** Genera `index.html`, `pages/*.html`, `css/base.css`, `js/layout.js` (HEAD, FOOT y modal reutilizables), `js/auth.js` (sesión, bloqueo y guardia por perfil), `js/login.js` y `js/data.js` (usuarios de prueba). Razona paso a paso cómo se bloquea el acceso cruzado antes de programarlo.

**Ajustes:** Sin frameworks ni módulos ES (debe abrir con doble clic), sin estilos ni scripts embebidos, contraste AA, responsivo, `label` y `aria-live` en los mensajes de error.

**Validación realizada:** 23 comprobaciones automáticas (login, bloqueo persistente, acceso cruzado, logout y menús).

---

## S2-01 · Pedidos y Pedido Ingresado (RIU 4 y 5) — Hito 3

**Rol:** Eres un desarrollador frontend senior, experto en HTML5 semántico, CSS3 y JavaScript sin frameworks.

**Escenario:** Trabajas en BunnyBlue. Ya existen la plantilla HEAD/BODY/FOOT, el login y el control de perfiles. Ahora se construyen la vista Pedidos y la vista Pedido Ingresado del perfil `user` (RIU 4 y 5), según los mockups de la Evaluación 2.

**Contenido:**
- Formulario: nombre (solo texto, máx. 255), RUN (formato 12.345.678-K, dígito verificador por módulo 11, K en mayúscula), teléfono (+código de país y número, máx. 12 dígitos), correo y dirección. Todos obligatorios.
- Tabla de detalle de 5 filas y 4 columnas (Cantidad, Producto, Valor unitario, Valor venta; las dos últimas deshabilitadas). Cantidad máxima 100. Producto con buscador que muestra coincidencias desde 3 letras consecutivas (ej.: «tal» → Tallarines, Tallo de apio…). Valores en CLP, con Valor venta = Cantidad × Valor unitario, y Total.
- Botones Agregar fila y Eliminar fila (no borra productos ingresados, deja siempre una fila en blanco, scroll con más de 10 filas), Borrar (con modal de confirmación) y Enviar (modal de error y campos destacados si falta alguno).
- Pedido Ingresado: tabla con checkbox de selección única, botones Editar (carga el pedido en la vista Pedidos) y Eliminar (con modal), y exigencia de seleccionar una fila antes de actuar.

**Estilo:** Código comentado en español, nombres claros, mensajes de validación breves y modales consistentes con los del login.

**Tarea:** Genera `pages/pedidos.html`, `pages/pedido-ingresado.html`, `js/pedidos.js`, `js/pedido-ingresado.js`, `js/validar.js` y `css/pedidos.css`, con los datos de prueba necesarios (catálogo de productos). Antes de programar, razona paso a paso las reglas de cada campo y de la tabla y lista los casos límite (CoT).

**Ajustes:** Sin librerías ni estilos o scripts embebidos; solo productos habilitados en el buscador; datos en `localStorage`; `label` y `aria-live`; diseño responsivo.

---

## S2-02 · Productos y Procesamiento de Pedido (RIU 6, 6.1–6.3 y 7) — Hito 4

**Rol:** Eres un desarrollador frontend senior, experto en HTML5 semántico, CSS3 y JavaScript sin frameworks.

**Escenario:** Trabajas en BunnyBlue, perfil `admin`. Las vistas del perfil `user` ya guardan pedidos en `localStorage`. Ahora se construyen la gestión de productos y el procesamiento de pedidos (RIU 6, 6.1, 6.2, 6.3 y 7).

**Contenido:**
- Vista Productos: tabla (Producto_Número, Nombre, Cantidad, Valor, Estado) con checkbox de selección única y botones Ingresar, Editar y Eliminar. Formulario con Borrar (modal), Guardar y Volver (modal); Eliminar con modal de confirmación.
- Reglas: cantidad 0 deshabilita el producto automáticamente; no se puede deshabilitar ni eliminar un producto usado en pedidos; el valor solo se modifica si el producto no está deshabilitado ni en uso.
- Procesamiento de Pedido en 2 pasos: Paso 1 (listado con checkbox de selección única y botón Procesar) y Paso 2 (datos del pedido en solo lectura, selector V.B. Sí/No/Pendiente y selector Enviar a Producción/Bodega, habilitado solo tras elegir V.B.; Aceptar solo con ambos completos; Volver regresa al Paso 1).

**Estilo:** Mismos modales y estilos que la vista Pedidos.

**Tarea:** Genera `pages/productos.html`, `pages/procesamiento.html`, `js/productos.js`, `js/procesamiento.js` y `css/admin.css`. Razona paso a paso las reglas de uso de cada producto antes de programarlas.

**Ajustes:** Sin librerías ni código embebido; selección única en ambas tablas; responsivo; accesibilidad básica.

---

## S3-01 · Refactorización, responsivo, pruebas e informe (hitos 5 y 6)

**Rol:** Eres un ingeniero QA/frontend senior.

**Escenario:** El código de las semanas 1 y 2 funciona; faltan los hitos 5 y 6 y revisar cada detalle frente a los RIU.

**Contenido:** Teléfono con código de país (máx. 12 dígitos); Borrar siempre visible; sin bloqueo automático de campos; Volver siempre con modal; guardia de acceso sin JavaScript embebido; plan de pruebas con casos positivos, negativos y de límite trazados a los RIU; matriz de trazabilidad Interfaz × RIU; informe de máximo 10 páginas.

**Estilo:** Reporte de defectos sin ocultarlos, con resultados medibles.

**Tarea:** Compara cada RIU con el código (CoT), lista las desviaciones, corrígelas, ejecuta pruebas reales en Chromium (escritorio, tablet y móvil) y repite el plan completo hasta que todos los casos pasen.

**Ajustes:** Cambios mínimos sobre la estructura existente; reporta los defectos hallados en lugar de ocultarlos.

**Resultado:** 67 casos, 67 aprobados, 0 errores de consola.

---

## Refinamiento manual (revisión crítica del código generado)
- [x] Logo oficial del grupo integrado en el HEAD.
- [x] Teléfono: la IA lo había limitado a celulares chilenos (`+569…`); se amplió a «código de país + número» según el RIU 4.
- [x] Se detectó que los campos se bloqueaban solos al completar el formulario; se eliminó ese comportamiento.
- [x] Las pruebas revelaron tres defectos reales (valor bloqueado en producto nuevo, validación tardía, desborde en móvil); se corrigieron y se repitió el plan.
- [x] Se eliminaron los `<script>` embebidos del HTML (guardia por `data-role`).
