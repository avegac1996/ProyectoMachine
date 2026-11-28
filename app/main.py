# UPSonify: back con FastAPI
# Sirve la pagina web (carpeta static) y la API que usa el front.
#
# Uso local:  python -m uvicorn main:app --reload --app-dir app
# Luego abrir http://127.0.0.1:8000

import os
import threading
import time

import requests
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from catalogo import leer_canciones, guardar_canciones, siguiente_id, ya_existe
from letras import buscar_en_lrclib, obtener_letra
from modelo import ModeloCoseno
from texto import limpiar, limpiar_consulta

CARPETA = os.path.dirname(os.path.abspath(__file__))
ESTATICOS = os.path.join(CARPETA, 'static')

TOP = 10              # canciones que devuelve la busqueda
RECOMENDADAS = 3      # recomendaciones por cada cancion
LINEAS_FRAGMENTO = 4  # lineas de letra que se muestran

app = FastAPI(title='UPSonify', description='Buscador y recomendador de canciones con el modelo coseno vectorial')

# El modelo se arma al iniciar y se vuelve a armar cada vez que cambia el catalogo.
# El candado evita que dos peticiones cambien el catalogo al mismo tiempo.
candado = threading.Lock()
canciones = leer_canciones()
modelo = ModeloCoseno(canciones)


def reentrenar():
    global modelo
    guardar_canciones(canciones)
    modelo = ModeloCoseno(canciones)


# ---------------------------------------------------------------- utilidades

def lineas_de(letra):
    lineas = []
    for linea in letra.split('\n'):
        linea = linea.strip()
        if linea != '':
            lineas.append(linea)
    return lineas


def fragmento(letra, idioma, raices_consulta):
    # buscamos el grupo de lineas donde mas aparecen las palabras de la consulta
    lineas = lineas_de(letra)
    if len(lineas) == 0:
        return []

    puntos = []
    for linea in lineas:
        _, raices = limpiar(linea, idioma)
        cuenta = 0
        for raiz in raices:
            if raiz in raices_consulta:
                cuenta += 1
        puntos.append(cuenta)

    mejor = 0
    mejor_puntos = -1
    for i in range(len(lineas)):
        total = sum(puntos[i:i + LINEAS_FRAGMENTO])
        if total > mejor_puntos:
            mejor = i
            mejor_puntos = total

    if mejor_puntos == 0:
        mejor = 0
    return lineas[mejor:mejor + LINEAS_FRAGMENTO]


def resumen(m, pos, coseno=None):
    # datos cortos de la cancion que esta en la posicion pos del modelo m
    cancion = m.canciones[pos]
    datos = {
        'id': cancion['id'],
        'titulo': cancion['titulo'],
        'artista': cancion['artista'],
        'album': cancion.get('album', ''),
        'idioma': 'es' if m.idiomas[pos] == 'spanish' else 'en',
    }
    if coseno is not None:
        datos['coseno'] = round(coseno, 4)
    return datos


def posicion_de(id_cancion):
    for pos in range(len(modelo.canciones)):
        if modelo.canciones[pos]['id'] == id_cancion:
            return pos
    raise HTTPException(status_code=404, detail='La canción no existe')


# ---------------------------------------------------------------------- API

@app.get('/api/estado')
def estado():
    espanol = 0
    for idioma in modelo.idiomas:
        if idioma == 'spanish':
            espanol += 1
    return {
        'canciones': modelo.N,
        'terminos': len(modelo.vocabulario),
        'espanol': espanol,
        'ingles': modelo.N - espanol,
    }


@app.get('/api/buscar')
def buscar(q: str):
    inicio = time.perf_counter()
    actual = modelo
    resultados, raices = actual.buscar(q, TOP)

    # las 10 canciones encontradas no pueden salir como recomendacion
    encontradas = []
    for resultado in resultados:
        encontradas.append(resultado[0])

    respuesta = []
    for pos, similitud, coseno_letra, coseno_titulo in resultados:
        datos = resumen(actual, pos, similitud)
        datos['coseno_letra'] = round(coseno_letra, 4)
        datos['coseno_titulo'] = round(coseno_titulo, 4)
        datos['fragmento'] = fragmento(actual.canciones[pos]['letra'], actual.idiomas[pos], raices)
        datos['recomendaciones'] = []
        for otra, similitud in actual.recomendar(pos, encontradas, RECOMENDADAS):
            datos['recomendaciones'].append(resumen(actual, otra, similitud))
        respuesta.append(datos)

    return {
        'consulta': q,
        'raices': raices,
        'resultados': respuesta,
        'milisegundos': round((time.perf_counter() - inicio) * 1000, 1),
    }


@app.get('/api/canciones')
def listar_canciones():
    lista = []
    for pos in range(modelo.N):
        datos = resumen(modelo, pos)
        lineas = lineas_de(modelo.canciones[pos]['letra'])
        datos['inicio'] = lineas[0] if len(lineas) > 0 else ''
        lista.append(datos)
    return lista


@app.get('/api/canciones/{id_cancion}')
def ver_cancion(id_cancion: int):
    pos = posicion_de(id_cancion)
    datos = resumen(modelo, pos)
    datos['letra'] = modelo.canciones[pos]['letra']
    datos['similares'] = []
    for otra, similitud in modelo.recomendar(pos, [], 5):
        datos['similares'].append(resumen(modelo, otra, similitud))
    return datos


class NuevaCancion(BaseModel):
    titulo: str
    artista: str
    album: str = ''
    letra: str = ''


@app.post('/api/canciones', status_code=201)
def agregar_cancion(nueva: NuevaCancion):
    titulo = nueva.titulo.strip()
    artista = nueva.artista.strip()
    letra = nueva.letra.strip()
    album = nueva.album.strip()

    if titulo == '' or artista == '':
        raise HTTPException(status_code=400, detail='Faltan el título o el artista')

    # si no mandan la letra, la buscamos en LRCLIB
    if letra == '':
        try:
            encontrada = obtener_letra(artista, titulo)
        except requests.RequestException:
            raise HTTPException(status_code=502, detail='No se pudo conectar con LRCLIB')
        if encontrada is None:
            raise HTTPException(status_code=404, detail='No se encontró la letra; escríbela a mano')
        letra = encontrada['letra']
        if album == '':
            album = encontrada['album']

    with candado:
        if ya_existe(canciones, titulo, artista):
            raise HTTPException(status_code=409, detail='La canción ya está en el catálogo')
        cancion = {'id': siguiente_id(canciones), 'titulo': titulo, 'artista': artista,
                   'album': album, 'letra': letra}
        canciones.append(cancion)
        reentrenar()

    return resumen(modelo, posicion_de(cancion['id']))


@app.delete('/api/canciones/{id_cancion}')
def borrar_cancion(id_cancion: int):
    with candado:
        for i in range(len(canciones)):
            if canciones[i]['id'] == id_cancion:
                borrada = canciones.pop(i)
                reentrenar()
                return {'borrada': borrada['titulo']}
    raise HTTPException(status_code=404, detail='La canción no existe')


@app.get('/api/lrclib')
def buscar_lrclib(q: str):
    try:
        encontradas = buscar_en_lrclib(q)
    except requests.RequestException:
        raise HTTPException(status_code=502, detail='No se pudo conectar con LRCLIB')

    for cancion in encontradas:
        cancion['en_catalogo'] = ya_existe(canciones, cancion['titulo'], cancion['artista'])
        cancion['inicio'] = ' / '.join(lineas_de(cancion['letra'])[:2])
    return encontradas


# ------------------------------------------------------------------ pagina

app.mount('/static', StaticFiles(directory=ESTATICOS), name='static')


@app.get('/')
def inicio():
    return FileResponse(os.path.join(ESTATICOS, 'index.html'))
