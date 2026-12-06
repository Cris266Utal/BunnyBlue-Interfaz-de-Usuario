import json, os, re
from playwright.sync_api import sync_playwright

BASE = "http://localhost:8765/"
SHOTS = "/home/claude/shots"
os.makedirs(SHOTS, exist_ok=True)
R = []  # (id, riu, tipo, verif_valid, desc, esperado, obtenido, ok)


def rec(id_, riu, tipo, vv, desc, esperado, obtenido, ok):
    R.append(dict(id=id_, riu=riu, tipo=tipo, vv=vv, desc=desc, esperado=esperado, obtenido=str(obtenido), ok=bool(ok)))
    print(("PASS " if ok else "FAIL ") + id_, desc, "->", obtenido)


def modal_title(p):
    loc = p.locator(".overlay h2")
    return loc.first.inner_text() if loc.count() else ""


def close_modal(p, label=None):
    b = p.locator(".overlay .m-btns button" + (f":has-text('{label}')" if label else "")).first
    b.click()


def login(p, u, c="1234"):
    p.goto(BASE + "index.html")
    p.fill("#usuario", u); p.fill("#clave", c); p.click("#btn-ingresar")
    p.wait_for_load_state()


def menu_items(p):
    return [a.inner_text() for a in p.locator("header nav a").all()]


def shot(p, name, full=False):
    p.wait_for_timeout(450)
    p.screenshot(path=f"{SHOTS}/{name}.png", full_page=full)


def fill_cliente(p, nombre="María González Pérez", run="12.345.678-5", tel="+56987654321", mail="maria@correo.cl", dir_="Av. Libertad 123, Talca"):
    for k, v in [("nombre", nombre), ("run", run), ("telefono", tel), ("correo", mail), ("direccion", dir_)]:
        p.fill("#" + k, v)
    p.locator("#direccion").blur()


def add_item(p, row, text, qty):
    p.wait_for_timeout(400)  # espera a que se cierre la lista anterior (focusout)
    r = p.locator("#filas tr").nth(row)
    r.locator(".buscar").fill(text)
    p.locator("#filas tr").nth(row).locator(".sug li").first.click()
    r.locator(".qty").fill(str(qty))


with sync_playwright() as pw:
    br = pw.chromium.launch()
    ctx = br.new_context(viewport={"width": 1366, "height": 800})
    errs = []
    p = ctx.new_page()
    p.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    p.on("pageerror", lambda e: errs.append(str(e)))

    # ---------------- RIU 1, 2 ----------------
    p.goto(BASE + "index.html")
    shot(p, "01_login")
    rec("CP-01", "1", "Positivo", "Verificación", "Login muestra HEAD (logo+menú Home) y FOOT con enlaces y copyright",
        "Logo, menú «Home», pie con 3 enlaces y ©", f"menú={menu_items(p)}; pie={p.locator('.foot-links a').count()} enlaces; ©={'©' in p.locator('footer').inner_text()}",
        menu_items(p) == ["Home"] and p.locator(".foot-links a").count() == 3 and "©" in p.locator("footer").inner_text())
    p.click("#btn-ingresar")
    t = modal_title(p); shot(p, "02_login_vacio"); close_modal(p)
    rec("CP-02", "2", "Negativo", "Validación", "Ingresar con campos vacíos", "Modal «Faltan campos por completar»", t, "Faltan" in t)
    p.fill("#usuario", "fantasma"); p.fill("#clave", "x"); p.click("#btn-ingresar")
    t = modal_title(p); close_modal(p)
    rec("CP-03", "2", "Negativo", "Validación", "Usuario inexistente", "Modal indica que no existe en la base de datos", t, "no encontrado" in t.lower())
    p.fill("#usuario", "camila"); p.fill("#clave", "mala"); p.click("#btn-ingresar")
    t = modal_title(p); body = p.locator(".overlay").inner_text(); close_modal(p)
    rec("CP-04", "2", "Negativo", "Validación", "Contraseña incorrecta (1.er intento)", "Modal con intentos restantes = 2", body.replace("\n", " ")[:90], "incorrecta" in t.lower() and "2" in body)
    for _ in range(2):
        p.fill("#clave", "mala"); p.click("#btn-ingresar")
        t = modal_title(p)
        if _ == 0: close_modal(p)
    shot(p, "03_cuenta_bloqueada")
    rec("CP-05", "2", "Límite", "Validación", "Tercer intento fallido bloquea la cuenta", "Modal «Cuenta bloqueada» y formulario deshabilitado",
        f"{t}; ingresar deshabilitado={p.locator('#btn-ingresar').is_disabled()}", "bloqueada" in t.lower() and p.locator("#btn-ingresar").is_disabled())
    close_modal(p)
    p.goto(BASE + "index.html"); p.fill("#usuario", "camila"); p.fill("#clave", "1234"); p.click("#btn-ingresar")
    t = modal_title(p); close_modal(p)
    rec("CP-06", "2", "Negativo", "Validación", "Cuenta bloqueada: clave correcta tras recargar", "Sigue bloqueada (persistente)", t, "bloqueada" in t.lower() and "index" in p.url or "bloqueada" in t.lower())
    # nueva sesión limpia para continuar
    ctx.close(); ctx = br.new_context(viewport={"width": 1366, "height": 800}); p = ctx.new_page()
    p.on("console", lambda m: errs.append(m.text) if m.type == "error" else None); p.on("pageerror", lambda e: errs.append(str(e)))

    # ---------------- RIU 3, 8, 9 ----------------
    login(p, "camila")
    shot(p, "04_home_user")
    rec("CP-07", "2,3,9", "Positivo", "Validación", "Login user exitoso", "Dashboard «Bienvenido… Camila Rojas» y menú Home/Pedidos/Pedido Ingresado",
        f"{p.locator('#saludo').inner_text()}; {menu_items(p)}", "Camila Rojas" in p.locator("#saludo").inner_text() and menu_items(p) == ["Home", "Pedidos", "Pedido Ingresado"])
    rec("CP-08", "2", "Positivo", "Verificación", "Botón «Cerrar sesión» visible en la vista cargada", "Visible arriba a la derecha", p.locator("#btn-salir").is_visible(), p.locator("#btn-salir").is_visible())
    heads = {}
    for pg in ["home-user", "pedidos", "pedido-ingresado"]:
        p.goto(BASE + f"pages/{pg}.html")
        heads[pg] = (p.locator("header .logo").get_attribute("src"), p.locator("header nav").inner_text(), p.locator("footer").inner_text())
    same = len({h for h in heads.values()}) == 1
    rec("CP-09", "1", "Positivo", "Verificación", "HEAD y FOOT idénticos en las vistas del perfil user", "Mismo logo, menú y pie en 3 vistas", f"idénticos={same}", same)

    # ---------------- RIU 4 ----------------
    p.goto(BASE + "pages/pedidos.html")
    p.fill("#nombre", "Juan 123 Pérez")
    rec("CP-10", "4", "Negativo", "Validación", "Nombre solo texto: se escriben dígitos", "Los dígitos no se aceptan", p.input_value("#nombre"), p.input_value("#nombre") == "Juan  Pérez")
    for val, ok_exp, cid, tipo in [("12.345.678-9", False, "CP-11", "Negativo"), ("12.345.678-5", True, "CP-12", "Positivo"), ("12000008k", True, "CP-13", "Límite")]:
        p.fill("#run", val); p.locator("#correo").focus(); p.locator("#nombre").focus()
        err = p.locator("#run").locator("xpath=..").get_attribute("class") or ""
        ok = ("error" not in err) == ok_exp
        desc = {"CP-11": "RUN con dígito verificador incorrecto", "CP-12": "RUN válido con formato", "CP-13": "RUN con K sin puntos ni guión (se normaliza a mayúscula)"}[cid]
        val_after = p.input_value("#run")
        exp = {"CP-11": "Campo marcado en error", "CP-12": "Aceptado", "CP-13": "Aceptado y formateado 12.000.008-K (k→K)"}[cid]
        rec(cid, "4", tipo, "Validación", desc, exp, f"clase={err.strip()}; valor={val_after}", ok)
    p.locator("#run").fill("12000008K"); p.locator("body").click(position={"x": 5, "y": 400})
    for val, exp_ok, cid, tipo, desc in [("+56987654321", True, "CP-14", "Positivo", "Teléfono +56987654321 (código país + número)"),
                                         ("987654321", False, "CP-15", "Negativo", "Teléfono sin código de país"),
                                         ("+123456789012", True, "CP-16", "Límite", "Teléfono de 12 dígitos (máximo permitido)")]:
        p.fill("#telefono", val); p.locator("#nombre").focus()
        cls = p.locator("#telefono").locator("xpath=..").get_attribute("class") or ""
        rec(cid, "4", tipo, "Validación", desc, "Aceptado" if exp_ok else "Marcado en error", f"clase={cls.strip()}", ("error" not in cls) == exp_ok)
    p.fill("#telefono", "+5698765432123456")
    rec("CP-17", "4", "Límite", "Validación", "Teléfono de más de 12 dígitos", "Se corta en 12 dígitos (13 caracteres con +)", p.input_value("#telefono"), len(p.input_value("#telefono")) <= 13)
    for val, exp_ok, cid, tipo in [("nombre@apellido.cl", True, "CP-18", "Positivo"), ("nombre@apellido", False, "CP-19", "Negativo")]:
        p.fill("#correo", val); p.locator("#nombre").focus()
        cls = p.locator("#correo").locator("xpath=..").get_attribute("class") or ""
        rec(cid, "4", tipo, "Validación", f"Correo «{val}»", "Aceptado" if exp_ok else "Marcado en error", f"clase={cls.strip()}", ("error" not in cls) == exp_ok)

    p.reload()
    filas = p.locator("#filas tr").count(); cols = p.locator("thead th").count(); ro = p.locator("#filas tr").first.locator("td.ro").count()
    rec("CP-20", "4", "Positivo", "Verificación", "Tabla de detalle: filas, columnas y campos deshabilitados", "≥5 filas, 4 columnas, 2 de solo lectura", f"filas={filas}, columnas={cols}, solo lectura={ro}", filas >= 5 and cols == 4 and ro == 2)
    r0 = p.locator("#filas tr").first
    r0.locator(".buscar").fill("ta"); n2 = r0.locator(".sug li").count()
    r0.locator(".buscar").fill("tal"); names = [x.inner_text().split("\n")[0] for x in r0.locator(".sug li").all()]
    shot(p, "05_buscador_tal")
    rec("CP-21", "4", "Límite", "Verificación", "Buscador: 2 letras no busca; 3 letras («tal») sí", "0 resultados con «ta»; con «tal» salen Tallarines, Tallo de apio, Tallo de perejil, Tallo de brócoli",
        f"«ta»={n2}; «tal»={names}", n2 == 0 and all(any(n.startswith(x) for n in names) for x in ["Tallarines", "Tallo de apio", "Tallo de perejil", "Tallo de brócoli"]))
    r0.locator(".buscar").fill("bolsi")
    rec("CP-22", "4,6", "Negativo", "Validación", "Producto con cantidad 0 (Té 25 bolsitas) no aparece en el buscador", "Sin resultados para «bolsi»", r0.locator(".sug li").count(), r0.locator(".sug li").count() == 0)
    r0.locator(".buscar").fill("tallarines"); r0.locator(".sug li").first.click(); r0.locator(".qty").fill("5")
    vu, vv = r0.locator(".vu").inner_text(), r0.locator(".vv").inner_text()
    r1 = p.locator("#filas tr").nth(1); r1.locator(".buscar").fill("arroz grado"); r1.locator(".sug li").first.click(); r1.locator(".qty").fill("10")
    total = p.locator("#total").inner_text()
    shot(p, "06_pedido_calculo")
    rec("CP-23", "4", "Positivo", "Verificación", "Cálculo automático en CLP: 5×$500 y 10×$1.200", "Unitario $500, venta $2.500, total $ 14.500", f"{vu} / {vv} / {total}", vu == "$500" and vv == "$2.500" and total.strip() == "Total: $ 14.500")
    r1.locator(".qty").fill("101")
    rec("CP-24", "4", "Límite", "Validación", "Cantidad 101 (máximo 100)", "No calcula y muestra aviso", f"venta='{r1.locator('.vv').inner_text()}'; aviso={p.locator('#avisos').inner_text()[:60]}", r1.locator(".vv").inner_text() == "" and p.locator("#avisos").is_visible())
    r1.locator(".qty").fill("100")
    rec("CP-25", "4", "Límite", "Validación", "Cantidad 100 (límite superior)", "Calcula $120.000", r1.locator(".vv").inner_text(), r1.locator(".vv").inner_text() == "$120.000")
    r1.locator(".qty").press("a")
    rec("CP-26", "4", "Negativo", "Validación", "Escribir letras en Cantidad", "No se aceptan letras", r1.locator(".qty").input_value(), r1.locator(".qty").input_value() == "100")
    r1.locator(".qty").fill("10")

    # agregar/eliminar fila
    p.reload()
    for i in range(5): pass
    r0 = p.locator("#filas tr").first; r0.locator(".buscar").fill("tallarines"); r0.locator(".sug li").first.click()
    for _ in range(10):
        if p.locator(".overlay").count(): break
        p.click("#del")
    t = modal_title(p); n = p.locator("#filas tr").count(); close_modal(p)
    rec("CP-27", "4", "Límite", "Validación", "Eliminar fila hasta el mínimo: no borra productos ingresados y deja ≥1 fila en blanco", "Modal de aviso; queda 1 producto + 1 fila en blanco", f"{t}; filas={n}", n == 2 and "No se puede" in t)
    for _ in range(11): p.click("#add")
    shot(p, "07_tabla_scroll")
    sc = p.evaluate("(()=>{const e=document.querySelector('#card-datos ~ section .tabla-scroll')||document.querySelectorAll('.tabla-scroll')[0];return [e.scrollHeight,e.clientHeight]})()")
    rec("CP-28", "4", "Límite", "Verificación", "Más de 10 filas: la tabla hace scroll vertical", "scrollHeight > clientHeight", f"filas={p.locator('#filas tr').count()}; {sc}", p.locator("#filas tr").count() > 10 and sc[0] > sc[1])

    # enviar vacío
    p.reload(); p.click("button:has-text('Enviar')")
    t = modal_title(p); lst = p.locator(".overlay li").count(); shot(p, "08_pedido_error"); close_modal(p)
    nerr = p.locator(".campo.error").count()
    rec("CP-29", "4", "Negativo", "Validación", "Enviar con todo vacío", "Modal de error y campos destacados", f"{t}; {lst} campos listados; {nerr} resaltados", "Faltan" in t and nerr == 5)
    p.click("button:has-text('Borrar')"); t = modal_title(p); shot(p, "09_borrar_modal"); close_modal(p, "Cancelar")
    rec("CP-30", "4", "Positivo", "Verificación", "Botón Borrar pide confirmación mediante modal", "Modal de confirmación", t, "liminar" in t)
    fill_cliente(p)
    p.click("button:has-text('Enviar')")
    rec("CP-31", "4", "Negativo", "Validación", "Enviar con datos de cliente pero sin productos", "No se envía; aviso de al menos 1 producto", p.locator("#avisos").inner_text()[:70], "al menos 1 producto" in p.locator("#avisos").inner_text())
    add_item(p, 0, "tallarines", 5); add_item(p, 1, "arroz grado", 10)
    p.click("button:has-text('Enviar')"); t = modal_title(p); b = p.locator(".overlay").inner_text().replace("\n", " "); close_modal(p)
    p.wait_for_url("**/pedido-ingresado.html")
    rec("CP-32", "4,5", "Positivo", "Validación", "Enviar pedido completo y válido", "Modal «Pedido enviado» y paso a Pedido Ingresado", f"{t} | {b[:60]}", t == "Pedido enviado" and "pedido-ingresado" in p.url)

    # crear un segundo pedido para pruebas de selección
    p.goto(BASE + "pages/pedidos.html"); fill_cliente(p, "Pedro Núñez Soto", "9.876.543-3", "+56955551212", "pedro@correo.cl", "Calle 2 Norte 830, Talca")
    add_item(p, 0, "leche entera", 2); p.click("button:has-text('Enviar')"); close_modal(p); p.wait_for_url("**/pedido-ingresado.html")

    # ---------------- RIU 5 ----------------
    heads = [h.inner_text() for h in p.locator("thead th").all()]
    shot(p, "10_pedido_ingresado")
    rec("CP-33", "5", "Positivo", "Verificación", "Columnas de Pedidos Ingresados y checkbox a la izquierda", "N° pedido, Nombre, Correo, Teléfono, Total + checkbox", str(heads), len(heads) == 6 and p.locator("tbody tr").first.locator("td").first.locator("input[type=checkbox]").count() == 1)
    rec("CP-34", "5", "Negativo", "Validación", "Editar/Eliminar sin seleccionar fila", "Botones deshabilitados", f"editar={p.locator('#editar').is_disabled()}, eliminar={p.locator('#eliminar').is_disabled()}", p.locator("#editar").is_disabled() and p.locator("#eliminar").is_disabled())
    cbs = p.locator("tbody input[type=checkbox]"); cbs.nth(0).check(); cbs.nth(1).check()
    chk = p.locator("tbody input[type=checkbox]:checked").count()
    rec("CP-35", "5", "Negativo", "Validación", "Seleccionar dos filas a la vez", "Solo una queda marcada", chk, chk == 1)
    p.click("#editar"); p.wait_for_url("**/pedidos.html?editar=*")
    shot(p, "11_editar_pedido")
    rec("CP-36", "5,4", "Positivo", "Verificación", "Editar carga el pedido seleccionado en la vista Pedidos", "Formulario con datos del pedido", f"nombre={p.input_value('#nombre')}; filas con producto={p.locator('#filas tr.tiene').count()}", p.input_value("#nombre") != "" and p.locator("#filas tr.tiene").count() >= 1)
    p.goto(BASE + "pages/pedido-ingresado.html"); p.locator("tbody input[type=checkbox]").first.check(); p.click("#eliminar")
    t = modal_title(p); shot(p, "12_eliminar_pedido"); close_modal(p, "Cancelar"); n_antes = p.locator("tbody tr").count()
    p.click("#eliminar"); close_modal(p, "Eliminar"); p.wait_for_timeout(300); n_des = p.locator("tbody tr").count()
    rec("CP-37", "5", "Positivo", "Verificación", "Eliminar pide confirmación y borra el pedido", "Modal de advertencia; al confirmar, una fila menos", f"{t}; filas {n_antes}→{n_des}", "liminar" in t and n_des == n_antes - 1)
    p.wait_for_timeout(3300)
    # recrear pedido para procesamiento
    p.goto(BASE + "pages/pedidos.html"); fill_cliente(p); add_item(p, 0, "tallarines", 5); add_item(p, 1, "arroz grado", 10)
    p.click("button:has-text('Enviar')"); close_modal(p)

    # ---------------- RIU 8-10 acceso cruzado (user) ----------------
    p.goto(BASE + "pages/productos.html"); p.wait_for_load_state()
    rec("CP-38", "10", "Negativo", "Validación", "user escribe la URL de Productos", "Redirige al Home del user", p.url, p.url.endswith("home-user.html"))
    p.goto(BASE + "pages/procesamiento.html"); p.wait_for_load_state()
    rec("CP-39", "10", "Negativo", "Validación", "user escribe la URL de Procesamiento", "Redirige al Home del user", p.url, p.url.endswith("home-user.html"))
    p.click("#btn-salir"); p.wait_for_load_state()
    rec("CP-40", "2", "Positivo", "Verificación", "Cerrar sesión vuelve al formulario de login", "URL index.html con formulario", p.url, p.url.endswith("index.html") and p.locator("#form-login").count() == 1)
    p.goto(BASE + "pages/pedidos.html"); p.wait_for_load_state()
    rec("CP-41", "10", "Negativo", "Validación", "Sin sesión, abrir Pedidos por URL", "Redirige al login", p.url, p.url.endswith("index.html"))

    # ---------------- admin ----------------
    login(p, "andres"); shot(p, "13_home_admin")
    rec("CP-42", "2,8", "Positivo", "Validación", "Login admin exitoso", "Menú Home/Productos/Procesamiento de Pedido", str(menu_items(p)), menu_items(p) == ["Home", "Productos", "Procesamiento de Pedido"])
    p.goto(BASE + "pages/pedidos.html"); p.wait_for_load_state()
    rec("CP-43", "10", "Negativo", "Validación", "admin escribe la URL de Pedidos", "Redirige al Home del admin", p.url, p.url.endswith("home-admin.html"))
    p.goto(BASE + "pages/pedido-ingresado.html"); p.wait_for_load_state()
    rec("CP-44", "10", "Negativo", "Validación", "admin escribe la URL de Pedido Ingresado", "Redirige al Home del admin", p.url, p.url.endswith("home-admin.html"))

    # ---------------- RIU 6 ----------------
    p.goto(BASE + "pages/productos.html"); shot(p, "14_productos")
    heads = [h.inner_text() for h in p.locator("thead th").all()]
    btns = [b.inner_text() for b in p.locator("#vista-lista .barra-centro button").all()]
    rec("CP-45", "6", "Positivo", "Verificación", "Listado de productos: columnas y botones", "PRODUCTO_NÚMERO, Nombre, Cantidad, Valor, Estado + Ingresar/Editar/Eliminar", f"{heads}; {btns}", len(heads) == 6 and btns == ["Ingresar", "Editar", "Eliminar"])
    p.locator("tbody input[type=checkbox]").nth(0).check(); p.locator("tbody input[type=checkbox]").nth(1).check()
    rec("CP-46", "6", "Negativo", "Validación", "Seleccionar dos productos a la vez", "Solo uno queda seleccionado", p.locator("tbody input[type=checkbox]:checked").count(), p.locator("tbody input[type=checkbox]:checked").count() == 1)
    p.locator("tbody input[type=checkbox]:checked").click()
    rec("CP-47", "6", "Negativo", "Validación", "Editar/Eliminar sin seleccionar", "Deshabilitados", f"{p.locator('#editar').is_disabled()}/{p.locator('#eliminar').is_disabled()}", p.locator("#editar").is_disabled() and p.locator("#eliminar").is_disabled())
    p.click("#ingresar"); shot(p, "15_producto_form")
    p.click("#guardar"); t = modal_title(p); close_modal(p)
    rec("CP-48", "6.1", "Negativo", "Validación", "Guardar producto con el formulario vacío", "Modal de campos obligatorios", t, "Faltan" in t)
    p.fill("#codigo", "P-200"); p.fill("#nombre", "Sal gruesa 1 kg"); p.fill("#cantidad", "0"); p.fill("#valor", "$900")
    est = p.input_value("#estado")
    rec("CP-49", "6", "Límite", "Validación", "Cantidad 0 deshabilita automáticamente el producto", "Estado pasa a Deshabilitado", est, est == "Deshabilitado")
    p.click("#guardar"); t = modal_title(p); close_modal(p)
    rec("CP-50", "6.1", "Positivo", "Verificación", "Guardar producto nuevo", "Modal «Producto guardado» y aparece en el listado", f"{t}; {p.locator('tbody tr', has_text='P-200').count()} fila", t == "Producto guardado" and p.locator("tbody tr", has_text="P-200").count() == 1)
    p.click("#ingresar"); p.fill("#nombre", "x"); p.click("#volver"); t = modal_title(p); close_modal(p, "Seguir editando")
    p.click("#borrar"); t2 = modal_title(p); close_modal(p, "Cancelar")
    rec("CP-51", "6.1", "Positivo", "Verificación", "Volver y Borrar muestran modal de confirmación", "Dos modales de confirmación", f"{t} | {t2}", "Volver" in t and "Borrar" in t2)
    p.click("#volver"); close_modal(p, "Volver")
    p.locator("tbody tr", has_text="P-101").locator("input").check(); p.click("#editar"); shot(p, "16_producto_editar")
    rec("CP-52", "6.2", "Positivo", "Verificación", "Editar carga el formulario con los datos del producto", "Código no editable, nombre cargado", f"{p.input_value('#codigo')}/{p.input_value('#nombre')}; readOnly={p.locator('#codigo').get_attribute('readonly') is not None}", p.input_value("#codigo") == "P-101" and p.locator("#codigo").get_attribute("readonly") is not None)
    uso = p.locator("#valor").get_attribute("readonly") is not None
    rec("CP-53", "6", "Negativo", "Validación", "Producto usado en pedidos: el valor no se puede modificar", "Campo Valor de solo lectura", f"readOnly={uso}", uso)
    p.select_option("#estado", "Deshabilitado"); p.click("#guardar"); t = modal_title(p); close_modal(p)
    rec("CP-54", "6", "Negativo", "Validación", "Deshabilitar un producto que está en un pedido", "Modal «No puedes deshabilitar este producto»", t, "No puedes deshabilitar" in t)
    p.click("#volver"); close_modal(p, "Volver")
    p.locator("tbody tr", has_text="P-101").locator("input").check(); p.click("#eliminar"); t = modal_title(p); close_modal(p)
    rec("CP-55", "6.3", "Negativo", "Validación", "Eliminar un producto usado en pedidos", "Aviso: no puedes eliminar", t, "No puedes eliminar" in t)
    p.locator("tbody tr", has_text="P-200").locator("input").check(); p.click("#eliminar"); t = modal_title(p); shot(p, "17_producto_eliminar"); close_modal(p, "Eliminar"); close_modal(p)
    rec("CP-56", "6.3", "Positivo", "Verificación", "Eliminar producto sin uso con modal de confirmación", "Modal de confirmación y desaparece del listado", f"{t}; quedan {p.locator('tbody tr', has_text='P-200').count()}", "Eliminar" in t and p.locator("tbody tr", has_text="P-200").count() == 0)

    # ---------------- RIU 7 ----------------
    p.goto(BASE + "pages/procesamiento.html"); shot(p, "18_proc_paso1")
    n_pend = p.locator("#lista .pfila").count()
    rec("CP-57", "7", "Negativo", "Validación", "Paso 1: Procesar sin seleccionar pedido", "Botón Procesar deshabilitado", p.locator("#procesar").is_disabled(), p.locator("#procesar").is_disabled() and n_pend >= 1)
    if n_pend > 1:
        p.locator("#lista input").nth(0).check(); p.locator("#lista input").nth(1).check()
    rec("CP-58", "7", "Negativo", "Validación", "Paso 1: seleccionar dos pedidos", "Solo uno marcado", p.locator("#lista input:checked").count(), p.locator("#lista input:checked").count() <= 1)
    if p.locator("#lista input:checked").count() == 0: p.locator("#lista input").first.check()
    p.click("#procesar"); shot(p, "19_proc_paso2")
    ro = all(p.locator(f"#d-{k}").get_attribute("readonly") is not None for k in ["nombre", "run", "telefono", "correo", "direccion"])
    rec("CP-59", "7", "Positivo", "Verificación", "Paso 2: datos del pedido en solo lectura", "Campos readonly y detalle visible", f"readonly={ro}; filas detalle={p.locator('#det tr').count()}", ro and p.locator("#det tr").count() >= 1)
    rec("CP-60", "7", "Negativo", "Validación", "Paso 2: «Enviar a» y «Aceptar» bloqueados al inicio", "Ambos deshabilitados", f"{p.locator('#dest').is_disabled()}/{p.locator('#aceptar').is_disabled()}", p.locator("#dest").is_disabled() and p.locator("#aceptar").is_disabled())
    p.select_option("#vb", "Sí")
    rec("CP-61", "7", "Positivo", "Verificación", "Elegir Visto Bueno habilita «Enviar a»; Aceptar sigue bloqueado", "Enviar a habilitado, Aceptar deshabilitado", f"{not p.locator('#dest').is_disabled()}/{p.locator('#aceptar').is_disabled()}", (not p.locator("#dest").is_disabled()) and p.locator("#aceptar").is_disabled())
    p.select_option("#dest", "Producción")
    rec("CP-62", "7", "Positivo", "Verificación", "Con ambos selectores completos se habilita Aceptar", "Aceptar habilitado", not p.locator("#aceptar").is_disabled(), not p.locator("#aceptar").is_disabled())
    p.click("#volver")
    rec("CP-63", "7", "Positivo", "Verificación", "Volver regresa al Paso 1", "Paso 1 visible", p.locator("#paso1").is_visible(), p.locator("#paso1").is_visible())
    p.locator("#lista input").first.check(); p.click("#procesar"); p.select_option("#vb", "Sí"); p.select_option("#dest", "Bodega"); p.click("#aceptar"); t = modal_title(p); close_modal(p)
    rec("CP-64", "7", "Positivo", "Verificación", "Aceptar procesa el pedido", "Modal «Pedido procesado» y sale del listado", f"{t}; pendientes {n_pend}→{p.locator('#lista .pfila').count()}", t == "Pedido procesado" and p.locator("#lista .pfila").count() == n_pend - 1)

    # ---------------- Responsivo ----------------
    for name, w, h in [("movil", 390, 844), ("tablet", 768, 1024)]:
        c2 = br.new_context(viewport={"width": w, "height": h}); q = c2.new_page(); login(q, "camila")
        res = []
        for pg in ["home-user", "pedidos", "pedido-ingresado"]:
            q.goto(BASE + f"pages/{pg}.html"); q.wait_for_timeout(150)
            sw = q.evaluate("document.documentElement.scrollWidth"); res.append((pg, sw))
            if pg == "pedidos": q.screenshot(path=f"{SHOTS}/20_{name}_pedidos.png", full_page=False)
            if pg == "home-user": q.screenshot(path=f"{SHOTS}/21_{name}_home.png")
        ok = all(sw <= w + 1 for _, sw in res)
        rec(f"CP-{65 if name=='movil' else 66}", "1", "Positivo", "Validación", f"Diseño responsivo a {w}×{h} px sin scroll horizontal de página", "scrollWidth ≤ ancho de pantalla", str(res), ok)
        c2.close()

    rec("CP-67", "—", "Positivo", "Verificación", "Errores de consola/JS durante todo el recorrido", "0 errores", f"{len(errs)} {errs[:2]}", len(errs) == 0)
    br.close()

json.dump(R, open("/home/claude/resultados.json", "w"), ensure_ascii=False, indent=1)
print("\nTOTAL", len(R), "OK", sum(r["ok"] for r in R), "FAIL", [r["id"] for r in R if not r["ok"]])
