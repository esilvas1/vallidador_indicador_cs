import pandas as pd
import os
import glob
def cargar_csv(nombre_parcial, tiene_encabezado=True):
    ruta_base = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data"))
    patron_busqueda = os.path.join(ruta_base, f"*{nombre_parcial}*.csv")
    archivos_encontrados = glob.glob(patron_busqueda)

    if not archivos_encontrados:
        raise FileNotFoundError(f"No se encontró ningún archivo que contenga '{nombre_parcial}' en {ruta_base}")
    elif len(archivos_encontrados) > 1:
        raise FileExistsError(f"Se encontraron múltiples archivos que coinciden con '{nombre_parcial}':\n" + "\n".join(archivos_encontrados))

    ruta = archivos_encontrados[0]
    #print(f"📄 Cargando archivo: {ruta}")

    # Configura el parámetro `header`
    header_param = 0 if tiene_encabezado else None

    return pd.read_csv(ruta, encoding="utf-8", dtype=str, header=header_param)
