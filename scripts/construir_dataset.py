# Construccion del dataset de UPSonify
# Lee la lista de canciones elegidas por el grupo (lista_canciones.csv), baja la letra
# de cada una desde la API de LRCLIB y guarda todo en datos/canciones.csv.
#
# Uso:  python scripts/construir_dataset.py

import csv
import os
import sys
import time

CARPETA = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(CARPETA, '..', 'app'))

from letras import obtener_letra
from catalogo import guardar_canciones

LISTA = os.path.join(CARPETA, 'lista_canciones.csv')


# 1. Leemos la lista de canciones
lista = []
with open(LISTA, 'r', encoding='utf-8') as f:
    for fila in csv.DictReader(f):
        lista.append((fila['artista'], fila['titulo']))

print('Canciones en la lista:', len(lista))
print('=' * 60)

# 2. Bajamos la letra de cada una
inicio = time.perf_counter()
canciones = []
no_encontradas = []

for i in range(len(lista)):
    artista, titulo = lista[i]
    try:
        cancion = obtener_letra(artista, titulo)
    except Exception as error:
        print('Error con', artista, '-', titulo, ':', error)
        cancion = None

    if cancion is None:
        no_encontradas.append(artista + ' - ' + titulo)
        print(i + 1, 'NO ENCONTRADA:', artista, '-', titulo)
        continue

    # guardamos el titulo y el artista como estan en nuestra lista
    cancion['titulo'] = titulo
    cancion['artista'] = artista
    cancion['id'] = len(canciones) + 1
    canciones.append(cancion)
    print(i + 1, 'ok:', artista, '-', titulo)

# 3. Guardamos el csv
guardar_canciones(canciones)

print('=' * 60)
print('Canciones guardadas:', len(canciones))
print('No encontradas:', len(no_encontradas))
for nombre in no_encontradas:
    print('  ', nombre)
print('Tiempo:', round(time.perf_counter() - inicio, 1), 'segundos')
