# Descarga de letras desde la API publica de LRCLIB (https://lrclib.net)
# No necesita clave. Se usa para armar el dataset y para agregar canciones desde la web.

import requests

API = 'https://lrclib.net/api'
CABECERAS = {'User-Agent': 'UPSonify/1.0 (proyecto universitario)'}


def a_cancion(item):
    # pasamos la respuesta de LRCLIB a nuestro formato
    return {
        'titulo': item.get('trackName') or '',
        'artista': item.get('artistName') or '',
        'album': item.get('albumName') or '',
        'letra': (item.get('plainLyrics') or '').strip(),
    }


def buscar_en_lrclib(consulta, maximo=10):
    # busca canciones por texto libre y devuelve solo las que tienen letra
    respuesta = requests.get(API + '/search', params={'q': consulta},
                             headers=CABECERAS, timeout=20)
    respuesta.raise_for_status()

    resultados = []
    vistos = []
    for item in respuesta.json():
        if item.get('instrumental') or not item.get('plainLyrics'):
            continue
        clave = (item['trackName'].lower(), item['artistName'].lower())
        if clave in vistos:
            continue
        vistos.append(clave)
        resultados.append(a_cancion(item))
        if len(resultados) == maximo:
            break
    return resultados


def obtener_letra(artista, titulo):
    # primero pedimos la cancion exacta; si no esta, buscamos por titulo y artista
    try:
        respuesta = requests.get(API + '/get',
                                 params={'artist_name': artista, 'track_name': titulo},
                                 headers=CABECERAS, timeout=20)
        if respuesta.status_code == 200:
            item = respuesta.json()
            if item.get('plainLyrics'):
                return a_cancion(item)
    except requests.RequestException:
        pass

    respuesta = requests.get(API + '/search',
                             params={'artist_name': artista, 'track_name': titulo},
                             headers=CABECERAS, timeout=20)
    if respuesta.status_code == 200:
        for item in respuesta.json():
            if item.get('plainLyrics') and not item.get('instrumental'):
                return a_cancion(item)
    return None
