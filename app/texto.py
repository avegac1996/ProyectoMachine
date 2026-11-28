# Limpieza del texto de las canciones y de las consultas
# Es la misma limpieza del deber 4: minusculas, sin tildes, sin caracteres
# especiales, sin stopwords y con stemming segun el idioma (español o ingles).

import re
import nltk
from nltk.corpus import stopwords
from nltk.stem import PorterStemmer, SnowballStemmer

nltk.download('stopwords', quiet=True)

CON_TILDE = 'áàâäãéèêëíìîïóòôöõúùûüç'
SIN_TILDE = 'aaaaaeeeeiiiiooooouuuuc'


def quitar_tildes(texto):
    # cambiamos cada letra con tilde por la misma letra sin tilde (la ñ no se toca)
    for i in range(len(CON_TILDE)):
        texto = texto.replace(CON_TILDE[i], SIN_TILDE[i])
    return texto


def normalizar(texto):
    # minusculas, sin tildes y sin caracteres especiales, luego tokenizamos
    texto = texto.lower()
    texto = quitar_tildes(texto)
    return re.sub(r'[^a-z0-9ñ]+', ' ', texto).split()


# Stopwords: a las del español tambien les quitamos las tildes
vacias_en = set(stopwords.words('english'))
vacias_es = set()
for palabra in stopwords.words('spanish'):
    vacias_es.add(quitar_tildes(palabra))

# Palabras de relleno que se repiten mucho en las letras y no dicen nada
RELLENO = {'oh', 'ooh', 'oooh', 'ah', 'aah', 'eh', 'yeah', 'ye', 'na', 'la', 'uh',
           'hey', 'woah', 'whoa', 'mmm', 'hmm', 'da', 'ay', 'yeh', 'ya'}

stemmer_en = PorterStemmer()
stemmer_es = SnowballStemmer('spanish')


def detectar_idioma(texto, palabras):
    # gana el idioma que tenga mas palabras en su lista de stopwords
    cuenta_en = 0
    cuenta_es = 0
    for palabra in palabras:
        # las palabras que estan en las dos listas no cuentan
        if palabra in vacias_en and palabra not in vacias_es:
            cuenta_en += 1
        if palabra in vacias_es and palabra not in vacias_en:
            cuenta_es += 1

    if cuenta_es > cuenta_en:
        return 'spanish'
    if cuenta_en > cuenta_es:
        return 'english'

    # si empatan, una tilde o una ñ en el texto original es español
    for letra in texto.lower():
        if letra in CON_TILDE or letra == 'ñ':
            return 'spanish'

    return 'english'


def limpiar(texto, idioma=None):
    # devuelve el idioma y la lista de raices del texto
    palabras = normalizar(texto)
    if idioma is None:
        idioma = detectar_idioma(texto, palabras)

    if idioma == 'spanish':
        vacias = vacias_es
        stemmer = stemmer_es
    else:
        vacias = vacias_en
        stemmer = stemmer_en

    raices = []
    for palabra in palabras:
        if palabra not in vacias and palabra not in RELLENO and len(palabra) > 1:
            raices.append(stemmer.stem(palabra))

    return idioma, raices


def limpiar_consulta(texto):
    # Si la consulta tiene stopwords de un solo idioma (o tildes/ñ), la limpiamos con ese idioma.
    # Si no se sabe (ej. "corazon partido", "stars"), la limpiamos con los dos stemmers
    # y juntamos las raices sin repetir.
    palabras = normalizar(texto)
    cuenta_en = 0
    cuenta_es = 0
    for palabra in palabras:
        if palabra in vacias_en and palabra not in vacias_es:
            cuenta_en += 1
        if palabra in vacias_es and palabra not in vacias_en:
            cuenta_es += 1

    tiene_tilde = False
    for letra in texto.lower():
        if letra in CON_TILDE or letra == 'ñ':
            tiene_tilde = True

    if cuenta_es > cuenta_en or (cuenta_es == cuenta_en and tiene_tilde):
        idioma, raices = limpiar(texto, 'spanish')
        return raices
    if cuenta_en > cuenta_es:
        idioma, raices = limpiar(texto, 'english')
        return raices

    idioma, raices_es = limpiar(texto, 'spanish')
    idioma, raices_en = limpiar(texto, 'english')
    raices = []
    for raiz in raices_es + raices_en:
        if raiz not in raices:
            raices.append(raiz)
    return raices
