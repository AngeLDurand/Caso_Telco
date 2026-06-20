import subprocess
import sys
import logging

# 1. INTEGRACIÓN DE LOGS: Configuración profesional
# Crea un archivo físico que guarda la hora, el nivel de severidad y el mensaje.
logging.basicConfig(
    filename='pipeline_auditoria.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    encoding='utf-8'
)

def ejecutar_script(ruta_script):
    logging.info(f"Iniciando ejecución de: {ruta_script}")
    try:
        # check=True lanza una excepción si el script falla
        subprocess.run([sys.executable, ruta_script], check=True)
        logging.info(f"Éxito: {ruta_script} finalizado correctamente.")
    except subprocess.CalledProcessError:
        # Si falla, registramos el ERROR CRÍTICO en el log de texto
        logging.error(f"Fallo detectado al ejecutar: {ruta_script}.")
        logging.critical("El pipeline se ha detenido para proteger la base de datos.")
        sys.exit(1)

def main():
    logging.info("========================================")
    logging.info("INICIO DE PIPELINE AUTOMATIZADO TELCO")
    logging.info("========================================")
    
    # Secuencia en cascada estricta
    scripts = [
        "scripts/ingesta.py",
        "scripts/limpieza_transformacion.py",
        "scripts/validacion_estructural_semantica.py",
        "scripts/carga_telco_supabase.py"
    ]

    for script in scripts:
        ejecutar_script(script)
        
    logging.info("========================================")
    logging.info("PIPELINE FINALIZADO EXITOSAMENTE")
    logging.info("========================================")
    print("Ejecución lista. Revisa 'pipeline_auditoria.log' para la evidencia técnica.")

if __name__ == "__main__":
    main()