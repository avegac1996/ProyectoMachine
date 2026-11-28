# Imagen para desplegar UPSonify (Hugging Face Spaces con Docker, Render o Railway)
FROM python:3.12-slim

# Hugging Face Spaces pide un usuario sin privilegios con id 1000
RUN useradd -m -u 1000 usuario
USER usuario
ENV PATH="/home/usuario/.local/bin:$PATH" \
    NLTK_DATA=/home/usuario/nltk_data

WORKDIR /home/usuario/upsonify

COPY --chown=usuario requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt && \
    python -c "import nltk; nltk.download('stopwords', quiet=True)"

COPY --chown=usuario app ./app
COPY --chown=usuario datos ./datos

# Render y Railway mandan el puerto en $PORT; Hugging Face usa 7860
ENV PORT=7860
EXPOSE 7860
CMD ["sh", "-c", "uvicorn main:app --app-dir app --host 0.0.0.0 --port ${PORT}"]
