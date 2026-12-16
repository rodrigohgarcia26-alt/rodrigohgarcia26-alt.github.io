#!/usr/bin/env python3
"""Genera el sitio (docs/*.html) desde datos.toml.

Es la página que pide Meta para verificar el negocio y publicar la app de Tech Provider:
inicio, aviso de privacidad, instrucciones para borrar datos y términos del servicio.

Uso:  python3 generar.py            → genera docs/ (lo que falte sale marcado en rojo)
      python3 generar.py --revisar  → solo dice qué falta (sale con error si falta algo)
"""
import datetime, html, pathlib, sys, tomllib

AQUI = pathlib.Path(__file__).resolve().parent
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]


def leer():
    d = tomllib.loads((AQUI / "datos.toml").read_text())
    faltan = [k for k in ("nombre_legal", "nombre_corto", "ciudad") if str(d.get(k, "")).strip() in ("", "FALTA")]
    tel = "".join(c for c in str(d.get("whatsapp", "")) if c.isdigit())
    if tel and len(tel) != 10:
        faltan.append("whatsapp (deben ser 10 dígitos)")
    if not str(d.get("correo", "")).strip() and not tel:
        faltan.append("correo o whatsapp (al menos un contacto)")
    d["whatsapp"] = tel
    return d, faltan


def campo(d, k, texto):
    v = str(d.get(k, "")).strip()
    if v in ("", "FALTA"):
        return f'<span class="falta">[{texto}]</span>'
    return html.escape(v)


ESTILO = """
  :root { --fondo:#f7f7f4; --sup:#ffffff; --texto:#1d1f24; --suave:#5d6270; --acento:#0f6b5c; --acento-suave:#e3f2ee; --linea:#e3e2dd; }
  @media (prefers-color-scheme: dark) { :root { --fondo:#131417; --sup:#1b1d22; --texto:#ecedf0; --suave:#a3a8b5; --acento:#5cc9b4; --acento-suave:#17322d; --linea:#2b2e36; } }
  * { box-sizing: border-box; }
  body { margin:0; background:var(--fondo); color:var(--texto); font:17px/1.65 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif; }
  .c { max-width: 760px; margin: 0 auto; padding: 0 18px; }
  header { padding: 56px 0 36px; border-bottom: 1px solid var(--linea); background: linear-gradient(160deg, var(--acento-suave), var(--fondo) 65%); }
  header .marca { color: var(--acento); font-weight: 600; letter-spacing: .02em; margin: 0 0 6px; }
  h1 { font-size: clamp(1.9rem, 5.5vw, 2.7rem); line-height: 1.15; margin: 0 0 12px; letter-spacing: -.02em; }
  header p { color: var(--suave); margin: 0; font-size: 1.08rem; }
  main { padding: 28px 0 40px; }
  h2 { font-size: 1.2rem; margin: 36px 0 10px; }
  .tarjetas { display: grid; gap: 14px; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); margin-top: 14px; }
  .t { background: var(--sup); border: 1px solid var(--linea); border-radius: 14px; padding: 18px; }
  .t strong { display: block; margin-bottom: 4px; }
  .t p { margin: 0; color: var(--suave); font-size: .95rem; }
  ol, ul { padding-left: 1.2em; } li { margin: 5px 0; }
  a { color: var(--acento); }
  .boton { display: inline-block; background: var(--acento); color: #fff; text-decoration: none; padding: 10px 18px; border-radius: 999px; font-weight: 600; margin: 6px 8px 0 0; }
  .falta { background: #ffe3e3; color: #b3261e; padding: 0 4px; border-radius: 4px; font-weight: 600; }
  .fecha { color: var(--suave); margin: 0 0 24px; }
  footer { border-top: 1px solid var(--linea); padding: 22px 0 40px; color: var(--suave); font-size: .92rem; }
  footer a { margin-right: 14px; }
"""


def pagina(d, titulo, descripcion, cuerpo, encabezado=""):
    meta = d.get("meta_verificacion", "").strip()
    meta_tag = f'\n<meta name="facebook-domain-verification" content="{html.escape(meta)}">' if meta else ""
    nombre = campo(d, "nombre_legal", "tu nombre legal")
    return f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(titulo)}</title>
<meta name="description" content="{html.escape(descripcion)}">{meta_tag}
<style>{ESTILO}</style>
</head>
<body>
{encabezado}
<main class="c">
{cuerpo}
</main>
<footer class="c">
  <p>{nombre} · Persona física con actividad empresarial · {campo(d, "ciudad", "tu ciudad")}, México</p>
  <p><a href="index.html">Inicio</a><a href="privacidad.html">Aviso de privacidad</a><a href="eliminacion-datos.html">Borrar mis datos</a><a href="terminos.html">Términos</a></p>
</footer>
</body>
</html>
"""


def contacto(d, en_linea=False):
    partes = []
    if d.get("whatsapp"):
        partes.append(f'<a class="boton" href="https://wa.me/52{d["whatsapp"]}">WhatsApp</a>' if not en_linea
                      else f'WhatsApp <a href="https://wa.me/52{d["whatsapp"]}">{d["whatsapp"]}</a>')
    if str(d.get("correo", "")).strip():
        c = html.escape(d["correo"].strip())
        partes.append(f'<a class="boton" href="mailto:{c}">{c}</a>' if not en_linea else f'el correo <a href="mailto:{c}">{c}</a>')
    if not partes:
        return '<span class="falta">[tu correo o WhatsApp de contacto]</span>'
    return (" o ".join(partes)) if en_linea else " ".join(partes)


def inicio(d):
    corto = campo(d, "nombre_corto", "tu nombre")
    enc = f"""<header><div class="c">
  <p class="marca">{corto}</p>
  <h1>Asistentes de WhatsApp para negocios locales</h1>
  <p>Instalo y atiendo asistentes automáticos en el WhatsApp de estéticas, barberías, cafeterías, taquerías, tiendas y otros negocios: contestan, agendan y toman pedidos a cualquier hora, y avisan al equipo cuando hace falta una persona.</p>
</div></header>"""
    cuerpo = f"""
<h2>Qué hace el asistente</h2>
<div class="tarjetas">
  <div class="t"><strong>Citas</strong><p>Muestra horarios libres, aparta, cambia y cancela citas en el calendario del negocio, y avisa a quien atiende.</p></div>
  <div class="t"><strong>Pedidos</strong><p>Enseña el menú con precios, calcula el total, toma pedidos para recoger y avisa al personal y al cliente.</p></div>
  <div class="t"><strong>Información</strong><p>Contesta horario, precios y ubicación, y le pasa al equipo a quien quiere comprar, apartar o hablar con alguien.</p></div>
</div>

<h2>Cómo trabajo</h2>
<ol>
  <li>El dueño del negocio me comparte sus servicios o su menú, su horario y los celulares de su equipo.</li>
  <li>Conecta el número de WhatsApp de su negocio con la plataforma oficial de WhatsApp (WhatsApp Business Platform de Meta). Puede seguir usando la app de WhatsApp Business en su celular.</li>
  <li>Instalo y pruebo su asistente, y lo mantengo funcionando. El equipo del negocio ve todas las conversaciones y puede intervenir cuando quiera.</li>
</ol>

<h2>Compromisos</h2>
<ul>
  <li>Solo uso la plataforma oficial de WhatsApp y respeto sus políticas.</li>
  <li>Los datos de los clientes de cada negocio se usan solo para atenderlos. No se venden ni se usan para publicidad sin su permiso (ver el <a href="privacidad.html">aviso de privacidad</a>).</li>
  <li>Las promociones solo llegan a clientes que aceptaron recibirlas, y pueden darse de baja en cualquier momento.</li>
</ul>

<h2>Contacto</h2>
<p>{contacto(d)}</p>
"""
    return pagina(d, f"{d.get('nombre_corto', '')} · Asistentes de WhatsApp para negocios".strip(" ·"),
                  "Instalación y operación de asistentes automáticos de WhatsApp para negocios locales en México.", cuerpo, enc)


def privacidad(d, fecha):
    nombre = campo(d, "nombre_legal", "tu nombre legal")
    cuerpo = f"""
<h1>Aviso de privacidad</h1>
<p class="fecha">Última actualización: {fecha}</p>
<p>Este aviso explica cómo {nombre} trata los datos personales relacionados con los asistentes de WhatsApp que instala y opera para negocios.</p>

<h2>1. Quién es responsable</h2>
<p><strong>{nombre}</strong>, persona física con actividad empresarial, con domicilio en {campo(d, "ciudad", "tu ciudad")}, México. Contacto: {contacto(d, en_linea=True)}.</p>
<ul>
  <li><strong>Datos de mis clientes (los negocios):</strong> soy responsable de los datos de contacto de los dueños y del equipo de cada negocio.</li>
  <li><strong>Datos de los clientes de cada negocio</strong> (las personas que le escriben a su WhatsApp): el responsable es el propio negocio, que tiene su propio aviso de privacidad. Yo los trato por encargo del negocio, solo para que funcione su asistente.</li>
</ul>

<h2>2. Qué datos se tratan</h2>
<ul>
  <li>Número de teléfono y nombre del perfil de WhatsApp.</li>
  <li>Los mensajes de texto que se envían al negocio y las respuestas del asistente.</li>
  <li>Lo necesario para atender: citas (servicio, fecha, hora y nombre) o pedidos (productos, total y hora para recoger).</li>
  <li>Si la persona acepta o no recibir promociones.</li>
  <li>De los negocios: nombre, nombre y celular de su equipo, servicios, precios y horario.</li>
</ul>
<p>No se piden datos bancarios, de salud ni otros datos sensibles.</p>

<h2>3. Para qué se usan</h2>
<ul>
  <li>Contestar preguntas, agendar citas o tomar pedidos.</li>
  <li>Avisar al equipo del negocio cuando alguien necesita a una persona.</li>
  <li>Mandar promociones solo a quien aceptó recibirlas.</li>
  <li>Revisar fallas y mejorar el funcionamiento del asistente.</li>
</ul>
<p>Los datos no se venden ni se usan para publicidad de terceros.</p>

<h2>4. Con quién se comparten</h2>
<p>Para que el asistente funcione, los datos pasan por estos proveedores, que los procesan por encargo:</p>
<ul>
  <li><strong>Meta (WhatsApp Business Platform):</strong> transporta los mensajes.</li>
  <li><strong>n8n</strong>, en un servidor de <strong>Hetzner</strong>: donde corre el asistente y se guardan sus tablas.</li>
  <li><strong>Anthropic (Claude):</strong> modelo de inteligencia artificial que redacta las respuestas.</li>
  <li><strong>Google (Google Calendar):</strong> agenda de los negocios de citas.</li>
</ul>
<p>Algunos proveedores procesan datos fuera de México. No se comparten con nadie más, salvo que una autoridad lo exija conforme a la ley.</p>

<h2>5. Cuánto tiempo se guardan</h2>
<ul>
  <li>El registro de mensajes para evitar duplicados se borra a los 2 días.</li>
  <li>La ficha de cliente (nombre, número de mensajes y preferencias) se guarda mientras el negocio use el asistente, o hasta que la persona pida borrarla.</li>
  <li>Citas y pedidos se conservan hasta 12 meses para aclaraciones.</li>
</ul>

<h2 id="derechos">6. Derechos ARCO y cómo borrar los datos</h2>
<p>Conforme a la Ley Federal de Protección de Datos Personales en Posesión de los Particulares, cualquier persona puede acceder a sus datos, corregirlos, cancelarlos u oponerse a su uso. Cómo pedirlo está en <a href="eliminacion-datos.html">Borrar mis datos</a>. Se responde en un máximo de 20 días hábiles.</p>

<h2>7. Cambios</h2>
<p>Si este aviso cambia, la nueva versión se publica en esta misma página con su fecha.</p>
"""
    return pagina(d, "Aviso de privacidad", "Aviso de privacidad de los asistentes de WhatsApp.", cuerpo)


def eliminacion(d, fecha):
    cuerpo = f"""
<h1>Cómo borrar tus datos</h1>
<p class="fecha">Última actualización: {fecha}</p>
<p>Si le escribiste al WhatsApp de un negocio que usa uno de mis asistentes y quieres que se borren tus datos (número, nombre, mensajes, citas, pedidos y preferencias):</p>
<ol>
  <li><strong>Escríbele al mismo número de WhatsApp del negocio</strong> el mensaje: <em>«Quiero borrar mis datos»</em>. El equipo del negocio recibe el aviso.</li>
  <li>O escríbeme directamente a {contacto(d, en_linea=True)}, con el nombre del negocio y el número de teléfono con el que escribiste.</li>
</ol>
<p>Borro tu ficha de cliente, tu historial de conversación y tus citas o pedidos en un máximo de <strong>20 días hábiles</strong>, y te confirmo por el mismo medio. Solo se conserva lo que la ley obligue a guardar.</p>
<p>Si quieres dejar de recibir promociones sin borrar nada más, responde <em>BAJA PROMOS</em> a cualquier promoción.</p>
"""
    return pagina(d, "Cómo borrar tus datos", "Instrucciones para eliminar los datos de los asistentes de WhatsApp.", cuerpo)


def terminos(d, fecha):
    nombre = campo(d, "nombre_legal", "tu nombre legal")
    cuerpo = f"""
<h1>Términos del servicio</h1>
<p class="fecha">Última actualización: {fecha}</p>
<ul>
  <li><strong>El servicio:</strong> {nombre} instala, configura y mantiene asistentes automáticos de WhatsApp para negocios, usando la WhatsApp Business Platform de Meta.</li>
  <li><strong>El negocio</strong> es dueño de su número, de sus datos y de la relación con sus clientes. Es responsable de que la información que da (precios, horarios, promociones) sea real, y de cumplir las políticas de WhatsApp y las leyes que le apliquen.</li>
  <li><strong>El asistente</strong> es automático y puede equivocarse. El equipo del negocio ve las conversaciones y puede corregir o atender directamente.</li>
  <li><strong>Mensajes:</strong> solo se mandan mensajes a quien escribió al negocio. Las promociones solo van a quien aceptó recibirlas, con opción de baja en cada una.</li>
  <li><strong>Costos de terceros</strong> (Meta, inteligencia artificial y servidor) se acuerdan con cada negocio.</li>
  <li><strong>Fin del servicio:</strong> cualquiera de las partes puede terminarlo avisando por escrito. El número sigue siendo del negocio, y sus datos se le entregan o se borran, según lo pida.</li>
</ul>
<p>Dudas: {contacto(d, en_linea=True)}.</p>
"""
    return pagina(d, "Términos del servicio", "Términos del servicio de asistentes de WhatsApp.", cuerpo)


def main():
    d, faltan = leer()
    if "--revisar" in sys.argv:
        if faltan:
            sys.exit("❌ Falta llenar en datos.toml: " + ", ".join(faltan))
        print("✓ datos.toml completo")
        return
    hoy = datetime.date.today()
    fecha = f"{hoy.day} de {MESES[hoy.month - 1]} de {hoy.year}"
    salida = AQUI / "docs"
    salida.mkdir(exist_ok=True)
    for archivo, texto in (("index.html", inicio(d)), ("privacidad.html", privacidad(d, fecha)),
                           ("eliminacion-datos.html", eliminacion(d, fecha)), ("terminos.html", terminos(d, fecha))):
        (salida / archivo).write_text(texto)
    (salida / ".nojekyll").write_text("")
    print(f"✓ docs/ generado (4 páginas)")
    if faltan:
        print("⚠️  Falta llenar en datos.toml (sale en rojo en la página): " + ", ".join(faltan))


if __name__ == "__main__":
    main()
