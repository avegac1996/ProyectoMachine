# Lectura y escritura del dataset de canciones (datos/canciones.csv)

import csv
import os

CARPETA = os.path.dirname(os.path.abspath(__file__))
ARCHIVO = os.path.join(CARPETA, '..', 'datos', 'canciones.csv')
COLUMNAS = ['id', 'titulo', 'artista', 'album', 'letra']


def leer_canciones(archivo=ARCHIVO):
    canciones = []
    if not os.path.exists(archivo):
        return canciones
    with open(archivo, 'r', encoding='utf-8', newline='') as f:
        for fila in csv.DictReader(f):
            fila['id'] = int(fila['id'])
            canciones.append(fila)
    return canciones


def guardar_canciones(canciones, archivo=ARCHIVO):
    os.makedirs(os.path.dirname(archivo), exist_ok=True)
    with open(archivo, 'w', encoding='utf-8', newline='') as f:
        escritor = csv.DictWriter(f, fieldnames=COLUMNAS)
        escritor.writeheader()
        for cancion in canciones:
            fila = {}
            for columna in COLUMNAS:
                fila[columna] = cancion.get(columna, '')
            escritor.writerow(fila)


def siguiente_id(canciones):
    mayor = 0
    for cancion in canciones:
        if cancion['id'] > mayor:
            mayor = cancion['id']
    return mayor + 1


def ya_existe(canciones, titulo, artista):
    # comparamos sin mayusculas ni espacios de mas
    for cancion in canciones:
        if (cancion['titulo'].strip().lower() == titulo.strip().lower() and
                cancion['artista'].strip().lower() == artista.strip().lower()):
            return True
    return False
