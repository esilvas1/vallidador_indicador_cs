import os
import oracledb
from sqlalchemy import create_engine

def open_conexion():
    #oracle_host = "CENS-TO11"
    oracle_host = os.getenv("ORACLE_HOST")
    oracle_port = os.getenv("ORACLE_PORT")
    #oracle_service_name = "BRAE"
    oracle_service_name = os.getenv("ORACLE_SERVICE_NAME")
    oracle_user = os.getenv("ORACLE_USER")
    #oracle_password = "iKEjvbvP"
    oracle_password = os.getenv("ORACLE_PASSWORD")

    missing = [
        name for name, value in [
            ("ORACLE_HOST", oracle_host),
            ("ORACLE_PORT", oracle_port),
            ("ORACLE_SERVICE_NAME", oracle_service_name),
            ("ORACLE_USER", oracle_user),
            ("ORACLE_PASSWORD", oracle_password),
        ]
        if not value
    ]
    if missing:
        raise ValueError(f"Faltan variables de entorno: {', '.join(missing)}")

    dsn = f"(DESCRIPTION=(ADDRESS=(PROTOCOL=TCP)(HOST={oracle_host})(PORT={oracle_port}))(CONNECT_DATA=(SERVICE_NAME={oracle_service_name})))"

    engine = create_engine(f"oracle+oracledb://{oracle_user}:{oracle_password}@?dsn={dsn}")

    try:
        conn = engine.connect()
        print("✅ BRAE DATABASE - ¡Conectado exitosamente!")
        return conn, engine  # Puedes usar ambos, y luego cerrarlos tú
    except Exception as e:
        print(f"❌ Error de conexión:\n{e}")
        return None, None