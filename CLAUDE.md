# CLAUDE.md

Proyecto del primer bimestre de **Aprendizaje Automático / Información No Estructurada** (Diego Vallejo-Huanga, UPS). El contexto general de la materia, los deberes y las convenciones del grupo están en `../CLAUDE.md`. El usuario habla español; responde en español.

## Repositorio

- Remoto: `https://github.com/avegac1996/ProyectoMachine.git` (rama `main`). El 28 nov 2026 estaba vacío, sin commits.
- La carpeta local se inicializó con `git init` y el remoto `origin`. Todavía no hay commits.
- **Claude no hace commit ni push.** Cuando haya cambios listos, avisa al usuario qué archivos subir y propone el mensaje del commit; el usuario los sube.
- `Worker Verification Letter.pdf` es el **enunciado del proyecto** (el nombre no corresponde al contenido). Sus tablas de rúbrica y ejemplos son imágenes; el texto se extrae con `pypdf` y las imágenes con `page.images` (ver la sección Entorno de `../CLAUDE.md`).

## Objetivo

Construir un buscador web de canciones que, dada una consulta, devuelve las 10 canciones más similares y, para cada una, recomienda 3 canciones similares distintas de esas 10. El enunciado lo llama UPSpotify; el grupo lo nombró **UPSonify** (UPS + *son* de sonido + *-ify* de Spotify).

## Requisitos mínimos (del enunciado)

1. Buscador web con un cuadro de búsqueda. La consulta se compara con las canciones mediante el **modelo coseno vectorial** (TF-IDF) y se muestra el top 10.
2. Para cada una de las 10 canciones, recomendar las **3 más similares** que no estén entre las 10 devueltas.
3. **Dataset propio** de canciones. Se recomienda sacar las letras de una base de datos por API. En la interfaz se muestra un fragmento corto de la letra de cada resultado.
4. El sistema debe estar **alojado en un servidor**, no solo en local.
5. Diagramas de bloques, pseudocódigo o flujogramas de los procesos (sugieren Visual Paradigm). El ejemplo del enunciado es un diagrama de bloques con cajas por etapa: fuente de datos (API), dataset, NLP, modelo y resultado.

Ejemplo de interfaz del enunciado: consulta "Vivo por amarte", lista Canción 1 a Canción 10 y, junto a cada una, un recuadro "Canciones similares" con tres recomendaciones.

### Puntos extra

- +1: buscar a partir de un **fragmento de audio** de la canción, pasándolo antes por speech recognition (voz a texto).
- +1: repetir el proceso del punto 1 con **embeddings de un LLM** (GPT, LLaMA, DeepSeek, etc.) en lugar de TF-IDF. Lectura sugerida: `https://huggingface.co/spaces/hesamation/primer-llm-embedding`.

## Entregables

- Un solo proyecto por grupo (máximo 6 personas), subido a la tarea de AVAC.
- Informe en **LaTeX con la plantilla Springer LNCS**, entre **6 y 12 páginas**, en español o inglés. Se entregan todos los ficheros LaTeX y el `.pdf` final.
- Código en Python (o R) con el modelo, más el dataset, los diagramas y demás archivos.
- Estructura mínima del informe:
  - Resumen (200 a 250 palabras)
  - Palabras clave (3 a 10)
  - Introducción: problema, contexto y estado del arte
  - Materiales y métodos: diagrama de bloques, algoritmo o pseudocódigo, software y hardware
  - Experimentos: gráficos, nubes de palabras, tiempos de ejecución, etc.
  - Conclusiones y prospectivas
  - Referencias: solo artículos científicos o libros (ScienceDirect, IEEE Xplore, MDPI, Springer, Taylor & Francis, Cengage, Wiley)
- Defensa oral: se elige al azar a un integrante, que puede apoyarse en código, diapositivas, etc.

## Rúbrica

Informe (100 puntos):

| Categoría | Puntos | Excelente |
|---|---|---|
| Redacción | 10 | Sin errores de gramática, ortografía ni puntuación |
| Organización | 10 | Muy bien organizada, párrafos bien redactados y con subtítulos |
| Calidad de la información | 60 | Claramente relacionada con el tema, con varias ideas secundarias o ejemplos |
| Diagramas e ilustraciones | 10 | Ordenados, precisos y que ayudan a entender el tema |
| Fuentes | 10 | Todas las fuentes y gráficas documentadas y en el formato pedido |

Presentación oral: dimensiones Social (3/10), Cognitiva (4/10) y Análisis (8/5, así aparece en el enunciado). En Análisis, excelente es plantear correctamente el proyecto; deficiente es tener errores conceptuales graves.

## Base técnica disponible en la materia

El modelo pedido ya se trabajó en clase y en los deberes; conviene reutilizarlo para que el grupo pueda explicarlo en la defensa:

- `../clases/tf_idf.py` y `../clases/tf_idf_y_coseno_vectorial_.py`: TF logarítmico `1 + log10(tf)`, DF, IDF `log10(N/df)`, TF-IDF, vectores unitarios y coseno por producto punto.
- `../subidos/deber_5.py`: normalización (`[^a-zA-Z0-9]` a espacio y minúsculas), stopwords de NLTK, Porter stemming, matriz término × documento, TF-IDF y coseno entre documentos. Es la base más cercana al proyecto.
- `../deber_4.py`: limpieza con detección de idioma español/inglés (stopwords y stemmer por idioma, tildes fuera, ñ conservada). Útil si el dataset mezcla canciones en español e inglés.

Para una consulta: se normaliza igual que las letras, se pesa con el IDF del corpus, se normaliza a vector unitario y se ordena por coseno contra todas las canciones. Las recomendaciones salen de la matriz de similitud canción × canción, saltando las 10 ya devueltas.

## Estado de la aplicación (28 nov 2026)

La aplicación funciona en local. Su uso está explicado en `README.md`.

- **Stack:** el back es FastAPI (`app/main.py`) y el front es HTML, CSS y JS sin framework (`app/static/`). FastAPI sirve las dos partes en un solo servidor. Las dependencias son `fastapi`, `uvicorn`, `numpy`, `nltk` y `requests`; no se usa `sklearn`, porque el TF-IDF es el de clase.
- **Dataset:** `scripts/lista_canciones.csv` tiene 309 canciones (artista y título) elegidas a mano: pop, rock, salsa, baladas y urbano, en español e inglés. `scripts/construir_dataset.py` baja las letras de LRCLIB (`lrclib.net`, sin clave) en unos 4 minutos y guarda `datos/canciones.csv`. Se encontraron las 309. Hay 148 en español y 161 en inglés, con 5444 términos en las letras. Se revisaron a mano las 7 letras que no contienen su título y son correctas.
- **Limpieza** (`app/texto.py`): es la del deber 4, más una lista `RELLENO` (oh, yeah, na...). Las canciones se limpian según el idioma detectado en la letra. La consulta se limpia con un solo idioma si tiene stopwords de uno solo o tildes; si no, con los dos stemmers y se juntan las raíces. Al principio se usaban siempre los dos, pero así «ella» no se quitaba como stopword y la consulta encontraba *Umbrella*.
- **Modelo** (`app/modelo.py`): la clase `MatrizTfIdf` calcula el TF-IDF y `ModeloCoseno` arma dos matrices, una de las letras y otra de título más artista. La similitud es `0.7·cos(letra) + 0.3·cos(título)`, ponderada como en el deber 5. Se agregó porque, con solo la letra, las búsquedas por título o artista fallaban. Las recomendaciones usan `similitud = letras·letrasᵀ` y saltan las 10 canciones del resultado.
- **Front:** el diseño es tipo app de música, con barra lateral en escritorio y barra superior más navegación inferior en celular (cambia a los 860 px). Tiene tema claro y oscuro: arranca con el del sistema, se guarda en `localStorage` con la clave `tema` y los colores están en variables CSS bajo `[data-tema]`. La marca usa un degradado violeta, rosa y naranja, el logo es `app/static/logo.svg` (una nota musical) y la fuente es Plus Jakarta Sans de Google Fonts. Cada canción tiene una carátula con degradado (una de 16 combinaciones de `PALETA`, elegida con un hash FNV-1a del título y el artista) y la inicial del título; no se descargan imágenes. Las vistas son Buscar (portada con sugerencias, que se compacta al buscar), Tu biblioteca (cuadrícula con filtros) y Agregar canciones. La ventana de una canción muestra la letra completa y las 5 más parecidas, y en el celular se abre desde abajo. El micrófono usa la Web Speech API del navegador (punto extra 1, solo funciona en Chrome o Edge). Al agregar o borrar se reescribe el CSV y se recalcula el modelo, con un `threading.Lock`.
- **Probado** en el navegador: búsqueda, fragmento resaltado, catálogo con filtro, agregar desde LRCLIB y a mano (con letra o sin ella), canciones repetidas (409), canciones inexistentes (404), borrar y la vista en celular. Una búsqueda tarda entre 20 y 70 ms. El micrófono **no se probó**, porque el navegador integrado no tiene micrófono.
- **Limitación conocida:** «vivo por ella» queda reducida a `viv` (por y ella son stopwords), y *Vivo por Ella* sale cuarta. Con un verso de la letra o con el artista sale primera. Sirve para la sección de experimentos del informe.
- **Servidor local:** la configuración `upspotify` está en `E:\u\machine\.claude\launch.json`, que no está en el repo. Ejecuta `python -m uvicorn main:app --app-dir royecto/app --port 8000`.
- **Despliegue:** el `Dockerfile` está listo para Hugging Face Spaces (puerto 7860) o Render (`$PORT`). Aún no se ha desplegado.

## Pendiente

- Desplegar en un servidor (requisito obligatorio). Hace falta una cuenta del grupo en Hugging Face o Render.
- Punto extra 2: embeddings de un LLM (por ejemplo `sentence-transformers`) como segundo modo de búsqueda.
- Informe LaTeX LNCS (carpeta `informe/`, todavía no existe) y diagramas de bloques.
- Idioma del informe, reparto de secciones y fecha de entrega (no aparece en el enunciado).

## Convenciones

- Integrantes en orden alfabético: Alejandro Valencia, Anthony Vega, Dilan Delgado, Juan Villacis, Liseth Pushug, Marco Espinosa.
- Código simple y explicable, al estilo de los deberes, porque cualquiera del grupo puede tener que defenderlo. Las librerías nuevas (web, API, embeddings) se justifican en el informe.
- No subir claves de API al repositorio: van en un archivo `.env` excluido con `.gitignore`.
- Python 3.12 en `C:\Users\jhossua\AppData\Local\Programs\Python\Python312\python.exe` (ver `../CLAUDE.md`).
- Sin emojis. El informe sigue la estructura del enunciado, no la de los deberes.
