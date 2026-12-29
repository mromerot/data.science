---
title: "Probar y publicar"
short_title: "7. Probar y publicar"
subtitle: "Pruebas automáticas, claves y cinco maneras de compartir la app"
authors:
  - name: Mauricio Romero T.
date: 2026-12-28
---

:::{important} Objetivos
Al terminar esta página podrá probar una app sin abrir el navegador, manejar claves sin publicarlas y elegir dónde ponerla en línea según su costo, su privacidad y sus límites.
:::

## Probar sin navegador

`AppTest` ejecuta la app, mueve los controles y lee lo que salió. Estas son las pruebas del [tablero](06-tablero.md):

:::{literalinclude} apps/tablero/test_tablero.py
:language: python
:::

```bash
pip install pytest
cd tablero
pytest
```

La última prueba recorre todos los departamentos en dos años. Encuentra los errores que uno no ve al abrir la app con los valores iniciales, como un departamento sin reportes.

`AppTest` no mira la pantalla. No sabe si un rótulo quedó cortado ni si un mapa se ve bien. Al hacer este tablero, las pruebas pasaban mientras el mapa quedaba completamente cubierto por un círculo. Abra siempre cada página antes de publicar.

## Claves

Si la app usa una clave (una API, una base de datos), nunca la escriba en el código. Guárdela en `.streamlit/secrets.toml`:

```toml
clave_api = "escriba-aqui-su-clave"

[base_de_datos]
usuario = "lectura"
```

Se lee con `st.secrets["clave_api"]` y `st.secrets["base_de_datos"]["usuario"]`. Agregue el archivo a `.gitignore` **antes** del primer *commit*:

```text
.streamlit/secrets.toml
```

:::{warning} Si una clave llegó a GitHub, ya no es secreta
Borrarla en otro *commit* no basta: sigue en el historial. Anúlela en el servicio que la emitió y cree otra.
:::

## Dónde publicarla

| Opción | Costo | Sirve para | Tenga en cuenta |
| --- | --- | --- | --- |
| **Red local** | Ninguno | Mostrarla a colegas en la misma oficina | Su computador debe quedar encendido |
| **Streamlit Community Cloud** | Gratis | Apps con código en GitHub | Se duerme sin visitas; una sola app privada; servidores en Estados Unidos |
| **stlite** (en el navegador) | Gratis, en cualquier sitio estático | Apps pequeñas con datos públicos | Todo queda a la vista; no todas las bibliotecas funcionan |
| **Docker** en un servidor propio o en la nube | El del servidor | Datos de la institución, control total | Usted lo mantiene |
| **Hugging Face Spaces** | Plan de pago | Demostrar modelos | Se crea como Space de Docker |

### Red local

`streamlit run app.py` imprime una dirección «Network URL». Quien esté en la misma red puede abrirla, si el cortafuegos lo permite. No tiene contraseña ni cifrado: no la use con datos reservados.

### Streamlit Community Cloud

1. Suba el proyecto a un repositorio de [GitHub](../vscode/06-git.md), con las carpetas `datos` y `tablero` tal como están.
2. Entre a <https://share.streamlit.io> con su cuenta de GitHub y presione **Create app**.
3. Indique el repositorio, la rama y el archivo de entrada: `tablero/app.py`.
4. En **Advanced settings**, elija la versión de Python con la que hizo las pruebas y pegue el contenido de `secrets.toml` si lo necesita.
5. Publique. La app queda en una dirección `.streamlit.app`, y cada *push* a esa rama la actualiza.

Community Cloud busca las dependencias primero en la carpeta del archivo de entrada y luego en la raíz. Use un solo archivo de dependencias, con la versión de Streamlit fija:

:::{literalinclude} apps/tablero/requirements.txt
:language: text
:::

Límites, según su documentación: la app se duerme tras 12 horas sin visitas y cualquiera que tenga acceso la despierta con un botón. La memoria llega a unos 2,7 GB (cifra de febrero de 2024, que puede cambiar sin aviso).

### stlite: sin servidor

[stlite](https://github.com/whitphx/stlite) ejecuta Python dentro del navegador con WebAssembly. Es lo que mueve las apps de las páginas [1](01-introduccion-streamlit.md), [3](03-controles.md) y [4](04-estado.md). Basta un archivo HTML, que puede ir en GitHub Pages:

```html
<!doctype html>
<html lang="es">
  <head>
    <meta charset="utf-8" />
    <title>Mi app</title>
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@stlite/browser@1.16.0/build/stlite.css" />
  </head>
  <body>
    <div id="root"></div>
    <script type="module">
      import { mount } from "https://cdn.jsdelivr.net/npm/@stlite/browser@1.16.0/build/stlite.js";
      mount({
        entrypoint: "app.py",
        files: { "app.py": { url: "./app.py" } },
        requirements: [],
      }, document.getElementById("root"));
    </script>
  </body>
</html>
```

La primera visita descarga unos 30 MB y tarda cerca de medio minuto. El código y los datos llegan completos al navegador, así que no sirve para nada reservado. Para verlo en su computador ábralo con un servidor (`python -m http.server`), no con doble clic.

### Docker

Este `Dockerfile` está en `mis-apps`, junto a `datos` y `tablero`:

:::{literalinclude} apps/Dockerfile
:language: dockerfile
:::

```bash
docker build -t tablero .
docker run --rm -p 8501:8501 tablero
```

Abra `http://localhost:8501`. Si es nuevo en Docker, empiece por [Docker en ciencia de datos](../docker/03-docker-en-ciencia-de-datos.md). Antes de abrirlo a internet necesita HTTPS y control de acceso.

### Hugging Face Spaces

Desde abril de 2025, Hugging Face ya no ofrece Streamlit como opción propia: la app se publica como **Space de Docker**. Los Spaces de Docker requieren hoy un plan de pago, mientras que los estáticos son gratis. En un Space de Docker, el puerto por defecto es 7860: cámbielo con `app_port: 8501` en el `README.md` del Space. La alternativa sin costo es un Space estático con stlite.

## Antes de compartir el enlace

- [ ] Las pruebas pasan y abrió cada página en claro, en oscuro y en el celular.
- [ ] Los filtros que no dejan datos muestran un mensaje, no un error.
- [ ] Las versiones están en `requirements.txt`.
- [ ] No hay claves ni datos personales en el repositorio.
- [ ] La página de metodología dice de dónde salen los datos, hasta qué fecha llegan y qué no muestran.

## Práctica

1. Escriba una prueba que compruebe que en 2019 las cifras no muestran cambio.
2. Su oficina quiere un tablero con nombres y cédulas de personas afectadas. ¿Cuál de las cinco opciones usaría?

:::{dropdown} Respuestas
**1.** Agréguela a `test_tablero.py`:

```python
def test_2019_no_tiene_comparacion(app):
    app.selectbox(key="anio").select(2019).run()
    assert all(not m.delta for m in app.metric)
```

**2.** Docker en un servidor de la institución, con control de acceso y HTTPS. Las demás opciones ponen datos personales en máquinas de terceros o los exponen sin contraseña. Antes de eso, pregúntese si el tablero necesita los nombres: casi siempre bastan los totales. En Colombia, la Ley 1581 de 2012 regula el tratamiento de datos personales.
:::

:::{seealso} Para seguir
- [De un modelo a producción](../aprendizaje/12-modelo-produccion.ipynb): una app de Streamlit que usa un modelo entrenado, con API y vigilancia.
- [Galería de apps de Streamlit](https://streamlit.io/gallery).
:::

## Fuentes

- Streamlit. (2026). *Get started with app testing*. <https://docs.streamlit.io/develop/concepts/app-testing/get-started>
- Streamlit. (2026). *Deploy your app on Community Cloud*. <https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy>
- Streamlit. (2026). *Manage your app*. <https://docs.streamlit.io/deploy/streamlit-community-cloud/manage-your-app>
- Streamlit. (2026). *Secrets management*. <https://docs.streamlit.io/develop/concepts/connections/secrets-management>
- Streamlit. (2026). *Deploy Streamlit using Docker*. <https://docs.streamlit.io/deploy/tutorials/docker>
- Hugging Face. (2026). *Spaces changelog*. <https://huggingface.co/docs/hub/spaces-changelog>
- Hugging Face. (2026). *Spaces overview*. <https://huggingface.co/docs/hub/spaces-overview>
- Tsuchiya, Y. *stlite: In-browser Streamlit*. <https://github.com/whitphx/stlite>
