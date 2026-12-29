# Capa Oculta

Sitio de [capaoculta.cl](https://capaoculta.cl): derecho, IA y datos personales.

- `contenido/ediciones/N.json`: una edición por archivo.
- `contenido/config.json`: correo de contacto y enlaces de los formularios.
- `plantilla/`: diseño y textos fijos.
- `docs/`: el sitio ya construido. No se edita a mano.

**Publicar una edición:** agregar su archivo en `contenido/ediciones/`, ejecutar `python3 construir.py` y subir los cambios. El programa se detiene si a una pieza le falta Input, Capa oculta u Output.

**Desde el correo:** `python3 importar.py correo.json` convierte el correo enviado de una edición en su archivo, sin cambiar el texto. Una tarea programada lo hace después de cada envío.

**GitHub Pages:** Settings → Pages → Deploy from a branch → `main` / `docs`.

Publicación automática comprobada el 29 de diciembre de 2026.
