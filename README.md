# UPSonify

Buscador y recomendador de canciones con el modelo coseno vectorial (TF-IDF).
Proyecto del primer bimestre de Aprendizaje Automático, Universidad Politécnica Salesiana.

Dada una consulta (parte de la letra, título o artista), devuelve las 10 canciones más similares con un fragmento de su letra y, para cada una, recomienda las 3 canciones más parecidas que no estén entre esas 10.

## Integrantes

- Alejandro Valencia
- Anthony Vega
- Dilan Delgado
- Juan Villacis
- Liseth Pushug
- Marco Espinosa

## Cómo funciona

1. **Dataset:** `scripts/lista_canciones.csv` tiene las canciones elegidas por el grupo (artista y título). `scripts/construir_dataset.py` baja la letra de cada una desde la API pública de [LRCLIB](https://lrclib.net) y guarda `datos/canciones.csv` (309 canciones: 148 en español y 161 en inglés).
2. **Limpieza** (`app/texto.py`): minúsculas, sin tildes (la ñ se conserva), sin caracteres especiales, tokenización, sin stopwords de NLTK y con stemming. El idioma de cada canción se detecta contando sus stopwords, y se usa Snowball para el español y Porter para el inglés.
3. **Modelo** (`app/modelo.py`): TF logarítmico `1 + log10(tf)`, IDF `log10(N/df)`, TF-IDF y vectores unitarios. Hay dos matrices, una de las letras y otra del título y el artista. La similitud de una consulta con una canción es:

   `similitud = 0.7 · coseno(letra) + 0.3 · coseno(título y artista)`

4. **Recomendaciones:** se usa la matriz de similitud entre canciones `V · Vᵀ` (coseno entre letras). Para cada una de las 10 canciones encontradas se toman las 3 más parecidas que no están en esa lista.
5. **Fragmento:** se muestran las 4 líneas seguidas de la letra donde más aparecen las raíces de la consulta.

## Estructura

```
app/
  main.py         API con FastAPI; también sirve la página
  modelo.py       TF-IDF, coseno y recomendaciones
  texto.py        limpieza del texto
  catalogo.py     lectura y escritura de datos/canciones.csv
  letras.py       conexión con LRCLIB
  static/         front: index.html, estilos.css, app.js, logo.svg
datos/
  canciones.csv   dataset (id, titulo, artista, album, letra)
scripts/
  lista_canciones.csv
  construir_dataset.py
Dockerfile        para desplegar en un servidor
```

## Página web

Diseño tipo app de música, con tema claro y oscuro (botón en la barra lateral o arriba en el celular) y adaptado a celular, tablet y escritorio.

- **Buscar:** caja de búsqueda, top 10 con fragmento resaltado, similitud (con el coseno de la letra y el del título) y 3 canciones similares por resultado. El botón del micrófono usa el reconocimiento de voz del navegador (Chrome o Edge) para buscar con un fragmento cantado.
- **Tu biblioteca:** todas las canciones en una cuadrícula con carátulas, con filtro por texto e idioma y orden por título, artista o más recientes. Al hacer clic en una canción se abre su letra completa y las 5 más parecidas.
- **Agregar canciones:** buscar en LRCLIB y agregar con un clic, o agregar a mano (si la letra queda vacía, se busca sola). Al agregar o borrar, el modelo se recalcula.

## API

| Método | Ruta | Qué hace |
|---|---|---|
| GET | `/api/buscar?q=...` | Top 10 con fragmento y 3 recomendaciones por canción |
| GET | `/api/canciones` | Lista del catálogo |
| GET | `/api/canciones/{id}` | Letra completa y 5 canciones similares |
| POST | `/api/canciones` | Agrega una canción (`titulo`, `artista`, `album`, `letra` opcional) |
| DELETE | `/api/canciones/{id}` | Borra una canción |
| GET | `/api/lrclib?q=...` | Busca canciones en LRCLIB |
| GET | `/api/estado` | Número de canciones, términos e idiomas |

La documentación interactiva está en `/docs`.

## Ejecutar en local

```
pip install -r requirements.txt
python -m uvicorn main:app --app-dir app --reload
```

Abrir http://127.0.0.1:8000

Para volver a armar el dataset (unos 4 minutos):

```
python scripts/construir_dataset.py
```

## Desplegar en un servidor

El `Dockerfile` sirve para Hugging Face Spaces (tipo Docker, puerto 7860), Render o Railway (usan la variable `PORT`).

En los planes gratuitos el disco no es permanente: las canciones que se agreguen desde la web se pierden cuando el servidor se reinicia, y queda el `canciones.csv` del repositorio.
