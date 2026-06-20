FROM python:3.11-slim

WORKDIR /app

# Copiamos e instalamos las librerías
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# CORRECCIÓN: En vez de copiar solo la carpeta 'app', 
# copiamos TODO tu proyecto (incluyendo scripts, data y ejecutar_pipeline.py)
COPY . .

EXPOSE 8000

# CORRECCIÓN: Ejecutamos el pipeline PRIMERO. 
# El comando "&&" significa "Y SI TODO SALE BIEN, ENTONCES..." levanta Uvicorn.
CMD python ejecutar_pipeline.py && uvicorn app.main:app --host 0.0.0.0 --port 8000