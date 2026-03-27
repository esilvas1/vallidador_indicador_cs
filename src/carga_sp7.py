import requests
import os
import pandas as pd
from datetime import datetime

def create_dataframe():
    # Paso 1: Obtener el token con usuario y contraseña
    auth_url = "https://gio.epm.com.co/omservices/api/login"
    #auth_url = "https://giotest.epm.com.co/omservices/api/login"

    # Cargar credenciales desde variables de entorno (configura estas en tu sistema)
    usuario = os.getenv("API_USER", "CENS\\ESILVAS")
    password = os.getenv("API_PASSWORD", "FCRM.0825+")

    fecha_actual = datetime.now().strftime("%Y-%m-%d %H:%M:%S.000")  # Agregamos milisegundos como .000
    fecha_desde = "2025-08-01 00:00:00.000"  # Ajusta la fecha de inicio según necesidad
    fecha_hasta = "2025-09-01 00:00:00.000"  # Puedes cambiar esto por otra fecha específica

    auth_payload = {
        "userID": usuario,
        "password": password
    }

    headers_auth = {
        "Content-Type": "application/json"
    }

    try:
        response_auth = requests.post(auth_url, json=auth_payload, headers=headers_auth)
        response_auth.raise_for_status()  # Lanza error si el código no es 200

        # Obtener el token
        token = response_auth.json().get("accessToken")
        if not token:
            raise ValueError("No se recibió un token válido.")

        print("Token obtenido correctamente.")
        print("Esto puede tardar unos minutos, por favor espere ...")

        # Paso 2: Usar el token para hacer la consulta
        #consulta_url = f"https://gio.epm.com.co/omservices/api/consulta/111?empresa=N&desde={fecha_desde}&hasta={fecha_hasta}"
        #consulta_url = f"https://gio.epm.com.co/omservices/api/consulta/14000?desde={fecha_desde}&hasta={fecha_hasta}"
        consulta_url = f"https://gio.epm.com.co/omservices/api/consulta/14000?desde=2025-08-01 00:00:00.000&hasta=2025-09-01 00:00:00.000"

        headers_consulta = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/json",
            "Content-Type": "application/json"
        }

        response_consulta = requests.get(consulta_url, headers=headers_consulta)
        response_consulta.raise_for_status()  # Manejo de error HTTP

        # Convertir la respuesta JSON en DataFrame
        data = response_consulta.json()

        if isinstance(data, list):  # Si la respuesta es una lista de diccionarios
            df = pd.DataFrame(data)
        else:
            df = pd.DataFrame([data])  # Si es un único diccionario, lo convierte en DataFrame de una fila

        #print(df.head())  # Mostrar las primeras filas del DataFrame
        #df.to_csv('Consulta_Eventos_Cens_Apertura_Cierre.csv');

        return df

    except requests.exceptions.RequestException as e:
        print(f"Error en la solicitud: {e}")
    except ValueError as e:
        print(f"Error en autenticación: {e}")
    except Exception as e:
        print(f"Error inesperado: {e}")
