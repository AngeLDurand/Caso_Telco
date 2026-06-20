import os
import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from app.db import get_db_connection, get_telco_data 

app = FastAPI(title="MVP pipeline telco")

# --- CONTRATAMOS AL EXPERTO (Con dirección GPS Absoluta) ---
# 1. Averiguamos la ruta exacta donde está este archivo main.py (la carpeta 'app')
DIRECTORIO_APP = os.path.dirname(os.path.abspath(__file__))
# 2. Subimos un nivel hacia atrás para llegar a la raíz (la carpeta 'mvp-dataops-telco')
DIRECTORIO_RAIZ = os.path.dirname(DIRECTORIO_APP)
# 3. Construimos la ruta blindada
ruta_modelo = os.path.join(DIRECTORIO_RAIZ, "artifacts", "predictor_churn_telco.joblib")

try:
    modelo_churn = joblib.load(ruta_modelo)
    print(f"¡ÉXITO! El Cerebro IA se ha cargado correctamente desde: {ruta_modelo}")
except Exception as e:
    modelo_churn = None
    print(f"Advertencia: No se pudo cargar el modelo IA. {e}")

@app.get("/")
def root():
    return {"message": "¡API MVP Telco activa!"}

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.get("/db-health")
def db_health_check():
    try:
        with get_db_connection() as conn:
            conn.execute("SELECT 1")
        return {"status": "ok", "message": "Conexión a la base de datos Supabase exitosa."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error crítico al conectar: {str(e)}")

@app.get("/clientes")
def leer_clientes(limit: int = 5):
    try:
        datos = get_telco_data(limit)
        return {"status": "ok", "cantidad": len(datos), "data": datos}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al leer la tabla: {str(e)}")

# --- ENDPOINT: LA BOLA DE CRISTAL (PREDICCIÓN) ---
@app.get("/predecir/{customerid}")
def predecir_fuga(customerid: int):
    if modelo_churn is None:
        raise HTTPException(status_code=500, detail="El cerebro IA no está disponible.")
        
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM telco_mvp WHERE customerid = %s", (customerid,))
                cliente = cur.fetchone()
        
        if not cliente:
            raise HTTPException(status_code=404, detail="Cliente no encontrado en la base de datos")

        df_cliente = pd.DataFrame([cliente])
        columnas_a_borrar = ["customerid", "fecha_procesamiento", "churn"]
        X_nuevo = df_cliente.drop(columns=columnas_a_borrar, errors="ignore")

        prediccion = modelo_churn.predict(X_nuevo)
        probabilidad = modelo_churn.predict_proba(X_nuevo)[0][1] 

        resultado = "Se fuga (Churn)" if prediccion[0] == 1 else "Se queda (Retención)"

        return {
            "status": "ok",
            "customerid": customerid,
            "prediccion_ia": resultado,
            "probabilidad_de_fuga_porcentaje": round(probabilidad * 100, 2)
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al predecir: {str(e)}")