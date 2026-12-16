# Sitio para la verificación de Meta

Tu página como persona física que da el servicio de asistentes de WhatsApp. Meta la pide para verificar el negocio y para la app de Tech Provider.

1. Llena `datos.toml`: tu nombre **exacto como en tu Constancia de Situación Fiscal**, tu ciudad y al menos un contacto.
2. `python3 generar.py` → revisa `docs/index.html` en el navegador.
3. `./publicar.sh` → la publica en `https://<tu-usuario>.github.io/`. Se niega mientras falte un dato. Correrlo otra vez solo la actualiza.

URLs para Meta (después de publicar):
- Sitio web del negocio: `https://<usuario>.github.io/`
- Política de privacidad: `…/privacidad.html`
- Instrucciones de eliminación de datos: `…/eliminacion-datos.html`
- Términos del servicio: `…/terminos.html`

Si Meta te pide verificar el dominio, pega su código en `meta_verificacion` de `datos.toml` y vuelve a correr `./publicar.sh`.
