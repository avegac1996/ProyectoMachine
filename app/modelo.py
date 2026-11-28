# Modelo coseno vectorial con TF-IDF
# Son las mismas formulas del codigo de clase (tf_idf.py) y del deber 5:
#   TF  = 1 + log10(tf)   si tf > 0, si no 0
#   IDF = log10(N / df)
#   peso = TF * IDF
# Cada documento se vuelve un vector unitario y el coseno es el producto punto.
#
# Como en el deber 5, la similitud final es una suma ponderada de dos cosenos:
#   similitud = 0.7 * coseno(letra) + 0.3 * coseno(titulo y artista)
# Asi una consulta con el nombre de la cancion o del artista tambien la encuentra.

import math
import numpy as np

from texto import limpiar, limpiar_consulta

PESO_LETRA = 0.7
PESO_TITULO = 0.3


class MatrizTfIdf:
    # TF-IDF de una lista de documentos ya limpios (listas de raices)

    def __init__(self, documentos):
        N = len(documentos)

        # 1. Vocabulario: cada raiz distinta es una columna
        self.vocabulario = {}
        for raices in documentos:
            for raiz in raices:
                if raiz not in self.vocabulario:
                    self.vocabulario[raiz] = len(self.vocabulario)
        V = len(self.vocabulario)

        if N == 0 or V == 0:
            self.idf = np.zeros(V)
            self.matriz = np.zeros((N, V))
            return

        # 2. Matriz de frecuencias tf (documento x termino)
        tf = np.zeros((N, V))
        for d in range(N):
            for raiz in documentos[d]:
                tf[d, self.vocabulario[raiz]] += 1

        # 3. TF logaritmico
        tf_log = np.zeros((N, V))
        positivos = tf > 0
        tf_log[positivos] = 1 + np.log10(tf[positivos])

        # 4. DF e IDF
        df = np.sum(tf > 0, axis=0)
        self.idf = np.log10(N / df)

        # 5. TF-IDF y vectores unitarios
        tf_idf = tf_log * self.idf
        normas = np.sqrt(np.sum(tf_idf ** 2, axis=1))
        normas[normas == 0] = 1
        self.matriz = tf_idf / normas[:, None]

    def vector(self, raices):
        # la consulta se pesa igual que un documento: TF logaritmico por el IDF del corpus
        vector = np.zeros(len(self.vocabulario))
        for raiz in raices:
            if raiz in self.vocabulario:
                vector[self.vocabulario[raiz]] += 1

        positivos = vector > 0
        vector[positivos] = (1 + np.log10(vector[positivos])) * self.idf[positivos]

        norma = math.sqrt(np.sum(vector ** 2))
        if norma > 0:
            vector = vector / norma
        return vector

    def cosenos(self, raices):
        # coseno de la consulta contra todos los documentos
        return self.matriz @ self.vector(raices)


class ModeloCoseno:

    def __init__(self, canciones):
        # canciones: lista de diccionarios con id, titulo, artista y letra
        self.canciones = canciones
        self.N = len(canciones)

        # 1. Limpiamos cada cancion. El idioma se detecta con la letra
        #    y se usa el mismo para limpiar el titulo y el artista.
        letras = []
        titulos = []
        self.idiomas = []
        for cancion in canciones:
            idioma, raices = limpiar(cancion['letra'])
            _, raices_titulo = limpiar(cancion['titulo'] + ' ' + cancion['artista'], idioma)
            letras.append(raices)
            titulos.append(raices_titulo)
            self.idiomas.append(idioma)

        # 2. Un TF-IDF para las letras y otro para titulo + artista
        self.letras = MatrizTfIdf(letras)
        self.titulos = MatrizTfIdf(titulos)
        self.vocabulario = self.letras.vocabulario

        # 3. Matriz de similitud entre canciones (V . V transpuesta), solo con las letras
        self.similitud = self.letras.matriz @ self.letras.matriz.T

    def buscar(self, consulta, cantidad=10):
        # devuelve [(posicion, similitud, coseno_letra, coseno_titulo)] y las raices de la consulta
        raices = limpiar_consulta(consulta)
        if self.N == 0:
            return [], raices

        coseno_letra = self.letras.cosenos(raices)
        coseno_titulo = self.titulos.cosenos(raices)
        similitud = PESO_LETRA * coseno_letra + PESO_TITULO * coseno_titulo

        orden = np.argsort(-similitud)
        resultados = []
        for pos in orden[:cantidad]:
            if similitud[pos] > 0:
                resultados.append((int(pos), float(similitud[pos]),
                                   float(coseno_letra[pos]), float(coseno_titulo[pos])))
        return resultados, raices

    def recomendar(self, pos, excluir, cantidad=3):
        # las canciones mas parecidas a la cancion pos, sin las que estan en excluir
        orden = np.argsort(-self.similitud[pos])
        recomendadas = []
        for otra in orden:
            otra = int(otra)
            if otra == pos or otra in excluir:
                continue
            if self.similitud[pos, otra] <= 0:
                break
            recomendadas.append((otra, float(self.similitud[pos, otra])))
            if len(recomendadas) == cantidad:
                break
        return recomendadas
