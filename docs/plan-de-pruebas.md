# Plan de pruebas – BunnyBlue (Clase 8)

Ejecución automatizada con Playwright + Chromium sobre un servidor local (`python -m http.server`). Script: `pruebas/automaticas/run_tests.py`; resultados crudos: `docs/resultados-pruebas.json`.

- **Verificación** = ¿construimos el sistema correctamente? (el componente hace lo que el RIU describe).
- **Validación** = ¿es el sistema correcto para el usuario? (reglas de negocio, datos erróneos, límites, restricciones).

**Resultado: 67 de 67 casos aprobados** (29 positivos, 28 negativos, 10 de límite).

| ID | RIU | Tipo | V/V | Caso | Resultado esperado | Resultado obtenido | Estado |
|---|---|---|---|---|---|---|---|
| CP-01 | 1 | Positivo | Verificación | Login muestra HEAD (logo+menú Home) y FOOT con enlaces y copyright | Logo, menú «Home», pie con 3 enlaces y © | menú=['Home']; pie=3 enlaces; ©=sí | Aprobado |
| CP-02 | 2 | Negativo | Validación | Ingresar con campos vacíos | Modal «Faltan campos por completar» | Faltan campos por completar | Aprobado |
| CP-03 | 2 | Negativo | Validación | Usuario inexistente | Modal indica que no existe en la base de datos | Usuario no encontrado | Aprobado |
| CP-04 | 2 | Negativo | Validación | Contraseña incorrecta (1.er intento) | Modal con intentos restantes = 2 | ! Contraseña incorrecta  La contraseña ingresada no es correcta. Intentos restantes: 2 (en | Aprobado |
| CP-05 | 2 | Límite | Validación | Tercer intento fallido bloquea la cuenta | Modal «Cuenta bloqueada» y formulario deshabilitado | Cuenta bloqueada; ingresar deshabilitado=sí | Aprobado |
| CP-06 | 2 | Negativo | Validación | Cuenta bloqueada: clave correcta tras recargar | Sigue bloqueada (persistente) | Cuenta bloqueada | Aprobado |
| CP-07 | 2,3,9 | Positivo | Validación | Login user exitoso | Dashboard «Bienvenido… Camila Rojas» y menú Home/Pedidos/Pedido Ingresado | Bienvenido/a, Camila Rojas; ['Home', 'Pedidos', 'Pedido Ingresado'] | Aprobado |
| CP-08 | 2 | Positivo | Verificación | Botón «Cerrar sesión» visible en la vista cargada | Visible arriba a la derecha | sí | Aprobado |
| CP-09 | 1 | Positivo | Verificación | HEAD y FOOT idénticos en las vistas del perfil user | Mismo logo, menú y pie en 3 vistas | idénticos=sí | Aprobado |
| CP-10 | 4 | Negativo | Validación | Nombre solo texto: se escriben dígitos | Los dígitos no se aceptan | Juan  Pérez | Aprobado |
| CP-11 | 4 | Negativo | Validación | RUN con dígito verificador incorrecto | Campo marcado en error | campo marcado en error | Aprobado |
| CP-12 | 4 | Positivo | Validación | RUN válido con formato | Aceptado | campo aceptado | Aprobado |
| CP-13 | 4 | Límite | Validación | RUN con K sin puntos ni guión (se normaliza a mayúscula) | Aceptado y formateado 12.000.008-K (k→K) | campo aceptado | Aprobado |
| CP-14 | 4 | Positivo | Validación | Teléfono +56987654321 (código país + número) | Aceptado | campo aceptado | Aprobado |
| CP-15 | 4 | Negativo | Validación | Teléfono sin código de país | Marcado en error | campo marcado en error | Aprobado |
| CP-16 | 4 | Límite | Validación | Teléfono de 12 dígitos (máximo permitido) | Aceptado | campo aceptado | Aprobado |
| CP-17 | 4 | Límite | Validación | Teléfono de más de 12 dígitos | Se corta en 12 dígitos (13 caracteres con +) | +569876543212 | Aprobado |
| CP-18 | 4 | Positivo | Validación | Correo «nombre@apellido.cl» | Aceptado | campo aceptado | Aprobado |
| CP-19 | 4 | Negativo | Validación | Correo «nombre@apellido» | Marcado en error | campo marcado en error | Aprobado |
| CP-20 | 4 | Positivo | Verificación | Tabla de detalle: filas, columnas y campos deshabilitados | ≥5 filas, 4 columnas, 2 de solo lectura | filas=5, columnas=4, solo lectura=2 | Aprobado |
| CP-21 | 4 | Límite | Verificación | Buscador: 2 letras no busca; 3 letras («tal») sí | 0 resultados con «ta»; con «tal» salen Tallarines, Tallo de apio, Tallo de perejil, Tallo de brócoli | «ta»=0; «tal»=['Tallarines', 'Tallarines integrales', 'Tallo de apio', 'Tallo de perejil', 'Tallo de brócoli'] | Aprobado |
| CP-22 | 4,6 | Negativo | Validación | Producto con cantidad 0 (Té 25 bolsitas) no aparece en el buscador | Sin resultados para «bolsi» | 0 | Aprobado |
| CP-23 | 4 | Positivo | Verificación | Cálculo automático en CLP: 5×$500 y 10×$1.200 | Unitario $500, venta $2.500, total $ 14.500 | $500 / $2.500 / Total: $ 14.500 | Aprobado |
| CP-24 | 4 | Límite | Validación | Cantidad 101 (máximo 100) | No calcula y muestra aviso | venta=''; aviso=La cantidad debe ser un número entero mayor a 0 (máximo 100) | Aprobado |
| CP-25 | 4 | Límite | Validación | Cantidad 100 (límite superior) | Calcula $120.000 | $120.000 | Aprobado |
| CP-26 | 4 | Negativo | Validación | Escribir letras en Cantidad | No se aceptan letras | 100 | Aprobado |
| CP-27 | 4 | Límite | Validación | Eliminar fila hasta el mínimo: no borra productos ingresados y deja ≥1 fila en blanco | Modal de aviso; queda 1 producto + 1 fila en blanco | No se puede eliminar la fila; filas=2 | Aprobado |
| CP-28 | 4 | Límite | Verificación | Más de 10 filas: la tabla hace scroll vertical | scrollHeight > clientHeight | filas=13; [563, 442] | Aprobado |
| CP-29 | 4 | Negativo | Validación | Enviar con todo vacío | Modal de error y campos destacados | Faltan campos por completar; 5 campos listados; 5 resaltados | Aprobado |
| CP-30 | 4 | Positivo | Verificación | Botón Borrar pide confirmación mediante modal | Modal de confirmación | ¿Eliminar este pedido? | Aprobado |
| CP-31 | 4 | Negativo | Validación | Enviar con datos de cliente pero sin productos | No se envía; aviso de al menos 1 producto | Debes agregar al menos 1 producto para enviar el pedido. | Aprobado |
| CP-32 | 4,5 | Positivo | Validación | Enviar pedido completo y válido | Modal «Pedido enviado» y paso a Pedido Ingresado | Pedido enviado / ✓ Pedido enviado  El pedido fue enviado correctamente. Total | Aprobado |
| CP-33 | 5 | Positivo | Verificación | Columnas de Pedidos Ingresados y checkbox a la izquierda | N° pedido, Nombre, Correo, Teléfono, Total + checkbox | ['SELECCIONAR', 'N° PEDIDO', 'NOMBRE COMPLETO', 'CORREO', 'TELÉFONO', 'TOTAL'] | Aprobado |
| CP-34 | 5 | Negativo | Validación | Editar/Eliminar sin seleccionar fila | Botones deshabilitados | editar=sí, eliminar=sí | Aprobado |
| CP-35 | 5 | Negativo | Validación | Seleccionar dos filas a la vez | Solo una queda marcada | 1 | Aprobado |
| CP-36 | 5,4 | Positivo | Verificación | Editar carga el pedido seleccionado en la vista Pedidos | Formulario con datos del pedido | nombre=Pedro Núñez Soto; filas con producto=1 | Aprobado |
| CP-37 | 5 | Positivo | Verificación | Eliminar pide confirmación y borra el pedido | Modal de advertencia; al confirmar, una fila menos | ¿Eliminar pedido #1001?; filas 2→1 | Aprobado |
| CP-38 | 10 | Negativo | Validación | user escribe la URL de Productos | Redirige al Home del user | home-user.html | Aprobado |
| CP-39 | 10 | Negativo | Validación | user escribe la URL de Procesamiento | Redirige al Home del user | home-user.html | Aprobado |
| CP-40 | 2 | Positivo | Verificación | Cerrar sesión vuelve al formulario de login | URL index.html con formulario | index.html | Aprobado |
| CP-41 | 10 | Negativo | Validación | Sin sesión, abrir Pedidos por URL | Redirige al login | index.html | Aprobado |
| CP-42 | 2,8 | Positivo | Validación | Login admin exitoso | Menú Home/Productos/Procesamiento de Pedido | ['Home', 'Productos', 'Procesamiento de Pedido'] | Aprobado |
| CP-43 | 10 | Negativo | Validación | admin escribe la URL de Pedidos | Redirige al Home del admin | home-admin.html | Aprobado |
| CP-44 | 10 | Negativo | Validación | admin escribe la URL de Pedido Ingresado | Redirige al Home del admin | home-admin.html | Aprobado |
| CP-45 | 6 | Positivo | Verificación | Listado de productos: columnas y botones | PRODUCTO_NÚMERO, Nombre, Cantidad, Valor, Estado + Ingresar/Editar/Eliminar | ['SELECCIONAR', 'PRODUCTO_NÚMERO', 'NOMBRE', 'CANTIDAD', 'VALOR', 'ESTADO']; ['Ingresar', 'Editar', 'Eliminar' | Aprobado |
| CP-46 | 6 | Negativo | Validación | Seleccionar dos productos a la vez | Solo uno queda seleccionado | 1 | Aprobado |
| CP-47 | 6 | Negativo | Validación | Editar/Eliminar sin seleccionar | Deshabilitados | ambos deshabilitados | Aprobado |
| CP-48 | 6.1 | Negativo | Validación | Guardar producto con el formulario vacío | Modal de campos obligatorios | Faltan campos por completar | Aprobado |
| CP-49 | 6 | Límite | Validación | Cantidad 0 deshabilita automáticamente el producto | Estado pasa a Deshabilitado | Deshabilitado | Aprobado |
| CP-50 | 6.1 | Positivo | Verificación | Guardar producto nuevo | Modal «Producto guardado» y aparece en el listado | Producto guardado; 1 fila | Aprobado |
| CP-51 | 6.1 | Positivo | Verificación | Volver y Borrar muestran modal de confirmación | Dos modales de confirmación | ¿Volver sin guardar? / ¿Borrar los campos? | Aprobado |
| CP-52 | 6.2 | Positivo | Verificación | Editar carga el formulario con los datos del producto | Código no editable, nombre cargado | P-101/Tallarines; solo lectura | Aprobado |
| CP-53 | 6 | Negativo | Validación | Producto usado en pedidos: el valor no se puede modificar | Campo Valor de solo lectura | solo lectura | Aprobado |
| CP-54 | 6 | Negativo | Validación | Deshabilitar un producto que está en un pedido | Modal «No puedes deshabilitar este producto» | No puedes deshabilitar este producto | Aprobado |
| CP-55 | 6.3 | Negativo | Validación | Eliminar un producto usado en pedidos | Aviso: no puedes eliminar | No puedes eliminar este producto | Aprobado |
| CP-56 | 6.3 | Positivo | Verificación | Eliminar producto sin uso con modal de confirmación | Modal de confirmación y desaparece del listado | ¿Eliminar Sal gruesa 1 kg (P-200)?; quedan 0 | Aprobado |
| CP-57 | 7 | Negativo | Validación | Paso 1: Procesar sin seleccionar pedido | Botón Procesar deshabilitado | sí | Aprobado |
| CP-58 | 7 | Negativo | Validación | Paso 1: seleccionar dos pedidos | Solo uno marcado | 1 | Aprobado |
| CP-59 | 7 | Positivo | Verificación | Paso 2: datos del pedido en solo lectura | Campos readonly y detalle visible | readonly=sí; filas detalle=2 | Aprobado |
| CP-60 | 7 | Negativo | Validación | Paso 2: «Enviar a» y «Aceptar» bloqueados al inicio | Ambos deshabilitados | ambos deshabilitados | Aprobado |
| CP-61 | 7 | Positivo | Verificación | Elegir Visto Bueno habilita «Enviar a»; Aceptar sigue bloqueado | Enviar a habilitado, Aceptar deshabilitado | ambos deshabilitados | Aprobado |
| CP-62 | 7 | Positivo | Verificación | Con ambos selectores completos se habilita Aceptar | Aceptar habilitado | sí | Aprobado |
| CP-63 | 7 | Positivo | Verificación | Volver regresa al Paso 1 | Paso 1 visible | sí | Aprobado |
| CP-64 | 7 | Positivo | Verificación | Aceptar procesa el pedido | Modal «Pedido procesado» y sale del listado | Pedido procesado; pendientes 2→1 | Aprobado |
| CP-65 | 1 | Positivo | Validación | Diseño responsivo a 390×844 px sin scroll horizontal de página | scrollWidth ≤ ancho de pantalla | [('home-user', 390), ('pedidos', 390), ('pedido-ingresado', 390)] | Aprobado |
| CP-66 | 1 | Positivo | Validación | Diseño responsivo a 768×1024 px sin scroll horizontal de página | scrollWidth ≤ ancho de pantalla | [('home-user', 768), ('pedidos', 768), ('pedido-ingresado', 768)] | Aprobado |
| CP-67 | — | Positivo | Verificación | Errores de consola/JS durante todo el recorrido | 0 errores | 0 [] | Aprobado |

## Cómo repetirlas
```
cd BunnyBlue-Interfaz-de-Usuario
python -m http.server 8765 &
pip install playwright && playwright install chromium
python pruebas/automaticas/run_tests.py
```

## Defectos hallados y corregidos durante la ejecución
- Un producto **nuevo** con cantidad 0 bloqueaba el campo Valor (obligatorio): ahora el bloqueo por «deshabilitado» solo aplica al editar.
- En **Pedidos**, los errores de formato solo aparecían al salir de todo el formulario: ahora se validan al salir de cada campo.
- En **móvil (390 px)** la vista Pedidos desbordaba en horizontal (596 px): se corrigió la grilla a `minmax(0,1fr)`.
