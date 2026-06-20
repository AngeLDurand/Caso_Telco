import os
import psycopg
from psycopg.rows import dict_row
from dotenv import load_dotenv

# Cargamos tus variables ocultas
load_dotenv()

def get_db_connection():
    # Usamos exactamente tu misma configuración segura
    return psycopg.connect(
        host=os.getenv("SUPABASE_DB_HOST"),
        port=os.getenv("SUPABASE_DB_PORT", "5432"),
        dbname=os.getenv("SUPABASE_DB_NAME", "postgres"),
        user=os.getenv("SUPABASE_DB_USER"),
        password=os.getenv("SUPABASE_DB_PASSWORD"),
        sslmode="require",
        row_factory=dict_row # Transforma los datos crudos en un diccionario fácil de leer
    )

def get_telco_data(limit: int = 10):
    # Abrimos la conexión, buscamos en tu tabla exacta y retornamos
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM telco_mvp LIMIT %s", (limit,))
            return cur.fetchall()