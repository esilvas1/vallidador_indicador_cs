import subprocess
import sys
import importlib
import os
from pandasgui import show
import logging
import warnings
import pandas
from pandas import to_datetime
import sweetviz as sv

def instalar_requisitos():
    ruta_requirements = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "requirements.txt"))
    if not os.path.exists(ruta_requirements):
        print(f"❌ El archivo {ruta_requirements} no existe.")
        sys.exit(1)

    with open(ruta_requirements, "r") as file:
        lineas = file.readlines()

    for linea in lineas:
        paquete = linea.strip()
        if not paquete or paquete.startswith("#"):
            continue  # Ignorar líneas vacías o comentarios

        # Extraer nombre del paquete sin versión (ej. "pandas" de "pandas==2.2.1")
        nombre_paquete = paquete.split("==")[0] if "==" in paquete else paquete

        try:
            importlib.import_module(nombre_paquete)
            print(f"✔️ '{nombre_paquete}' ya está instalado.")
        except ImportError:
            print(f"📦 Instalando '{paquete}'...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", paquete])
    print(f"ℹ️ Librerias instaladas correctamente")

def crear_CONSOLIDADO_QE():
    print("")
    print("crear archivo CONSOLIDADO_QE uniendo arhcivos CSV")
    ruta_base = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
    directorio_proyecto = os.path.join(ruta_base, 'ValidacionAjusteMensual')
    ruta_salida = os.path.join(directorio_proyecto, 'data')
    directorio = os.path.join(ruta_salida, 'Descargados QE')
    ruta_mas_nombre = os.path.join(ruta_salida, 'CONSOLIDADO_QE_TEMP.csv')

    print("Extraccion de arcivos de QEnergia")
    """from unir_archivos_csv import combinar_csv
    combinar_csv(directorio, ruta_mas_nombre)"""

    from unir_archivos_zip import combinar_zip_con_csv
    combinar_zip_con_csv(directorio, ruta_mas_nombre)


    print("Cargar archivos CSV")
    print("Creando dataframe")
    from loader import cargar_csv
    CONSOLIDADO_QE  = cargar_csv("CONSOLIDADO_QE_TEMP",False) #crea el dataframe
    CONSOLIDADO_QE.columns = ["CODIGO_EVENTO", "FECHA_INI", "FECHA_FIN", "CODIGO_ELEMENTO", "TIPO_ELEMENTO", "CAUSA_CREG", "ESTADO_EVENTO", "ZNI", "AG" , "AP"] #asigna encabezado


    print("Eliminar filas donde CODIGO_EVENTO es NaN o solo espacios")
    print("Elminacion de filas con CODIGO_EVENTO = NaN")
    CONSOLIDADO_QE = CONSOLIDADO_QE[
        CONSOLIDADO_QE["CODIGO_EVENTO"].notna() &
        (CONSOLIDADO_QE["CODIGO_EVENTO"].astype(str).str.strip() != '')
        ]

    print("Agregando conlumna llave KEY")
    CONSOLIDADO_QE.insert(0, "KEY", CONSOLIDADO_QE["CODIGO_EVENTO"].astype(str) + "-" + CONSOLIDADO_QE["CODIGO_ELEMENTO"].astype(str)) #agrega una columna KEY

    print("crear df con solo cierres")
    print("Creando dataframe SOLO_CIERRES")
    SOLO_CIERRES = CONSOLIDADO_QE[
        CONSOLIDADO_QE["FECHA_INI"].isna()
        ]

    print("elimina solo cierres de df: CONSOLIDADO_QE")
    print("Eliminacion de registro con solo cierres")
    CONSOLIDADO_QE = CONSOLIDADO_QE[
        CONSOLIDADO_QE["FECHA_INI"].notna()#no esta vacio - contiene un valor
        ]

    print("Traer los cierres al dataframe CONSOLIDADO_QE desde SOLO_CIERRES")
    print("Fusionar sin perder información")
    print("Creando columnas adcionales para traer informacion del cierre del evento")
    TEMP_MERGE = CONSOLIDADO_QE.merge(
        SOLO_CIERRES[["KEY", "FECHA_FIN"]],
        on="KEY",
        how="left",
        suffixes=('', '_cierre')
    )

    print("Solo actualizar FECHA_FIN si el valor original es vacío o NaN")
    print("Realizando actualización LEGO")
    TEMP_MERGE["FECHA_FIN"] = TEMP_MERGE["FECHA_FIN"].mask(
        TEMP_MERGE["FECHA_FIN"].astype(str).str.strip().isin(['', 'nan']),
        TEMP_MERGE["FECHA_FIN_cierre"]
    )

    print("Elimina las columnas extras del merge")
    print("Elminacion de columnas adcionales")
    CONSOLIDADO_QE = TEMP_MERGE.drop(columns=["FECHA_FIN_cierre"])

    print("crea el archivo csv CONSOLIDADO_QE")
    print("Creacion del archivo CONSOLIDADO_QE")
    if os.path.exists(os.path.join(ruta_salida, 'CONSOLIDADO_QE.csv')):
        os.remove(os.path.join(ruta_salida, 'CONSOLIDADO_QE.csv'))
        print(f"✅ Archivo eliminado: {os.path.join(ruta_salida, 'CONSOLIDADO_QE.csv')}")
    else:
        print(f"⚠️ El archivo no existe: {os.path.join(ruta_salida, 'CONSOLIDADO_QE.csv')}")

    CONSOLIDADO_QE.to_csv(os.path.join(ruta_salida, 'CONSOLIDADO_QE.csv'), index=False)

    print("Eliminacion del archivo CONSOLIDADO_QE_TEMP")
    if os.path.exists(os.path.join(ruta_salida, 'CONSOLIDADO_QE_TEMP.csv')):
        os.remove(os.path.join(ruta_salida, 'CONSOLIDADO_QE_TEMP.csv'))
        print(f"✅ Archivo eliminado: {os.path.join(ruta_salida, 'CONSOLIDADO_QE_TEMP.csv')}")
    else:
        print(f"⚠️ El archivo no existe: {os.path.join(ruta_salida, 'CONSOLIDADO_QE_TEMP.csv')}")

    cantidad = CONSOLIDADO_QE[CONSOLIDADO_QE["FECHA_FIN"].isna()].shape[0]
    print(f"Count of FECHA_FIN IS NULL: {cantidad}")

    print("Silenciar INFO de pandasgui")
    logging.getLogger('pandasgui').setLevel(logging.CRITICAL)

    print("Silenciar FutureWarnings")
    warnings.simplefilter(action='ignore', category=FutureWarning)

    print(f"✅ Data CONSOLIDADO_QE creada!")

    #show(CONSOLIDADO_QE)

def crear_CONSOLIDADO_SP7():

    print("");#salto de linea

    ruta_base = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
    directorio_proyecto = os.path.join(ruta_base, 'ValidacionAjusteMensual')
    ruta_salida = os.path.join(directorio_proyecto, 'data')
    #directorio = os.path.join(ruta_salida, 'Descargados QE')

    print("crear el dataframe REPORTE_SP7")
    from loader import cargar_csv
    REPORTE_SP7 = cargar_csv("Consulta_Eventos_Cens_Apertura_Cierre", True)

    #from carga_sp7 import create_dataframe
    #REPORTE_SP7 = create_dataframe()

    print("Eliminar duplicados del dataframe")
    REPORTE_SP7 = REPORTE_SP7.drop_duplicates()

    print("Crear dataframe REPORTE_IUA")
    REPORTE_IUA = cargar_csv("cens_TransformadoresReportados", True)

    print("BUSCARV o LEFT OUTER JOIN para traer IUA desde REPORTE_IUA a REPORTE_SP7")
    REPORTE_SP7 = REPORTE_SP7.merge(
        REPORTE_IUA[["CodigoNodo", "IUA"]],
        left_on="Nodo",
        right_on="CodigoNodo",
        how="left"
    )
    print("Elimina las columnas extras del merge")
    REPORTE_SP7 = REPORTE_SP7.drop(columns=["CodigoNodo"])

    print("Agregar columna KEY al df CONSOLIDADO_SP7")
    REPORTE_SP7.insert(0, "KEY",
                           REPORTE_SP7["Maniobra Apertura"].astype(str) +
                           "-" + 
                           REPORTE_SP7["IUA"].astype(str)
                           )  # agrega una columna KEY

    print("agregar columna DURACION para la duracion entre los intervalos de tiempo de los eventos")
    formato = "%d/%m/%Y %H:%M:%S.%f"
    REPORTE_SP7["DURACION_min"] = (to_datetime(REPORTE_SP7["Fecha_Energizacion"], format=formato) -
                                   to_datetime(REPORTE_SP7["Fecha_Desenergizacion"], format=formato)
                                  ).dt.total_seconds() / 60

    print("Crear dataframe del REPORTE MENSUAL")
    REPORTE_MM = cargar_csv("CENS_RMTA",False)

    print("Agregar nombre de columnas al df REPORTE_MM")
    REPORTE_MM.columns = ["CODIGO_EVENTO", "FECHA_INI", "FECHA_FIN", "CODIGO_ELEMENTO", "TIPO_ELEMENTO",
                              "CAUSA_CREG", "ESTADO_EVENTO", "ZNI", "AG", "AP", "TIPO_AJUSTE", "COD_RADICADO"]

    print("Agregar llave al df REPORTE_MM (KEY)")
    REPORTE_MM.insert(0, "KEY",
                           REPORTE_MM["CODIGO_EVENTO"].astype(str) +
                           "-" +
                           REPORTE_MM["CODIGO_ELEMENTO"].astype(str)
                           )  # agrega una columna KEY

    print("Traer la columna TIPO_AJUSTE del df REPORTE_MM al df REPORTE_SP7")
    REPORTE_SP7 = REPORTE_SP7.merge(
        REPORTE_MM[["KEY", "TIPO_AJUSTE"]],
        on="KEY",
        how="left"
    )

    print("Reemplazar valores nulos en la columna TIPO_AJUSTE con '0'")
    REPORTE_SP7["TIPO_AJUSTE"] = REPORTE_SP7["TIPO_AJUSTE"].fillna('0')

    print("Cambiar el nombre de la columna")
    REPORTE_SP7.rename(columns={"TIPO_AJUSTE": "REPORTE_MM"}, inplace=True)

    print("Agregar columna del formato diario")
    print("Cargar df de CONSOLIDADO_QE")
    CONSOLIDADO_QE = cargar_csv("CONSOLIDADO_QE", True)  # crea el dataframe

    print("Traer marca de reporte diario al df REPORTE_SP7 desde CONSOLIDADO_QE")
    REPORTE_SP7 = REPORTE_SP7.merge(
        CONSOLIDADO_QE[["KEY", "TIPO_ELEMENTO"]],
        on="KEY",
        how="left"
    )

    print("Reemplazar valores nulos en la columna TIPO_ELEMENTO con '0'")
    REPORTE_SP7["TIPO_ELEMENTO"] = REPORTE_SP7["TIPO_ELEMENTO"].fillna('0')

    print("Cambiar el nombre de la columna TIPO_ELEMENTO a REPORTE_DD")
    REPORTE_SP7.rename(columns={"TIPO_ELEMENTO": "REPORTE_DD"}, inplace=True)

    print("Agregar columna de Noreportados")
    print("Crear df NO_REPORTADOS")
    NO_REPORTADOS = cargar_csv("Noreportados", True)

    print("Agregar llave al df NO_REPORTADOS (KEY)")
    NO_REPORTADOS.insert(0, "KEY",
                           NO_REPORTADOS["CodigoEvento"].astype(str) +
                           "-" +
                           NO_REPORTADOS["CodigoElemento"].astype(str)
                           )  # agrega una columna KEY

    print("Traer marca de NO_REPORTADOS al df REPORTE_SP7 desde NO_REPORTADOS")
    REPORTE_SP7 = REPORTE_SP7.merge(
        NO_REPORTADOS[["KEY", "CausasNoReportado"]],
        on="KEY",
        how="left"
    )

    print("Crear CONSOLIDADO_SP7 en csv")
    REPORTE_SP7.to_csv(os.path.join(ruta_salida, 'CONSOLIDADO_SP7.csv'), index=False)

    print("Silenciar INFO de pandasgui")
    logging.getLogger('pandasgui').setLevel(logging.CRITICAL)
    print("Silenciar FutureWarnings")
    warnings.simplefilter(action='ignore', category=FutureWarning)

    print("Print(REPORTE_SP7.columns)")
    print(f"✅ Data CONSOLIDADO_SP7 creada!")


    #report = sv.analyze(REPORTE_SP7)
    #report.show_html("reporte_df.html")  # Se abrirá automáticamente en el navegador

    #show(REPORTE_SP7)


def crear_CONSOLIDADO_XM():

    # crear archivo CONSOLIDADO_XM uniendo arhcivos CSV
    print("")#salto de linea
    ruta_base = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
    directorio_proyecto = os.path.join(ruta_base, 'ValidacionAjusteMensual')
    ruta_salida = os.path.join(directorio_proyecto, 'data')
    directorio = os.path.join(ruta_salida, 'Descargados XM')
    ruta_mas_nombre = os.path.join(ruta_salida, 'CONSOLIDADO_XM_TEMP.csv')

    print("Extraccion de arcivos de XM")
    from unir_archivos_csv import combinar_csv
    combinar_csv(directorio, ruta_mas_nombre)

    # --- Cargar archivos CSV ---
    print("Creando dataframe")
    from loader import cargar_csv
    CONSOLIDADO_XM  = cargar_csv("CONSOLIDADO_XM_TEMP",False) #crea el dataframe
    CONSOLIDADO_XM.columns = ["CODIGO_EVENTO",
                              "FECHA_INI",
                              "FECHA_FIN",
                              "CODIGO_ELEMENTO",
                              "TIPO_ELEMENTO",
                              "CAUSA_CREG",
                              "ESTADO_EVENTO",
                              "ZNI",
                              "AG" ,
                              "AP"] #asigna encabezado


    # Eliminar filas donde CODIGO_EVENTO es NaN o solo espacios
    print("Elminacion de filas con CODIGO_EVENTO = NaN")
    CONSOLIDADO_XM = CONSOLIDADO_XM[
        CONSOLIDADO_XM["CODIGO_EVENTO"].notna() &
        (CONSOLIDADO_XM["CODIGO_EVENTO"].astype(str).str.strip() != '')
        ]

    print("Agregando conlumna llave KEY")
    CONSOLIDADO_XM.insert(0, "KEY", CONSOLIDADO_XM["CODIGO_EVENTO"].astype(str) + "-" + CONSOLIDADO_XM["CODIGO_ELEMENTO"].astype(str)) #agrega una columna KEY

    #crear df con solo cierres
    print("Creando dataframe SOLO_CIERRES")
    SOLO_CIERRES = CONSOLIDADO_XM[
        CONSOLIDADO_XM["FECHA_INI"].isna()
        ]

    #elimina solo cierres de df: CONSOLIDADO_QE
    print("Eliminacion de registro con solo cierres")
    CONSOLIDADO_XM = CONSOLIDADO_XM[
        CONSOLIDADO_XM["FECHA_INI"].notna()#no esta vacio - contiene un valor
        ]

    #Traer los cierres al dataframe CONSOLIDADO_QE desde SOLO_CIERRES
    # Fusionar sin perder información
    print("Creando columnas adcionales para traer informacion del cierre del evento")
    TEMP_MERGE = CONSOLIDADO_XM.merge(
        SOLO_CIERRES[["KEY", "FECHA_FIN"]],
        on="KEY",
        how="left",
        suffixes=('', '_cierre')
    )

    # Solo actualizar FECHA_FIN si el valor original es vacío o NaN
    print("Realizando actualización LEGO")
    TEMP_MERGE["FECHA_FIN"] = TEMP_MERGE["FECHA_FIN"].mask(
        TEMP_MERGE["FECHA_FIN"].astype(str).str.strip().isin(['', 'nan']),
        TEMP_MERGE["FECHA_FIN_cierre"]
    )

    # Elimina las columnas extras del merge
    print("Elminacion de columnas adcionales")
    CONSOLIDADO_XM = TEMP_MERGE.drop(columns=["FECHA_FIN_cierre"])

    #crea el archivo csv CONSOLIDADO_QE
    print("Creacion del archivo CONSOLIDADO_XM")
    if os.path.exists(os.path.join(ruta_salida, 'CONSOLIDADO_XM.csv')):
        os.remove(os.path.join(ruta_salida, 'CONSOLIDADO_XM.csv'))
        print(f"✅ Archivo eliminado: {os.path.join(ruta_salida, 'CONSOLIDADO_XM.csv')}")
    else:
        print(f"⚠️ El archivo no existe: {os.path.join(ruta_salida, 'CONSOLIDADO_XM.csv')}")

    CONSOLIDADO_XM.to_csv(os.path.join(ruta_salida, 'CONSOLIDADO_XM.csv'), index=False)

    #Elimina el archivo csv CONSOLIDADO_QE_TEMP
    print("Eliminacion del archivo CONSOLIDADO_XM_TEMP")
    if os.path.exists(os.path.join(ruta_salida, 'CONSOLIDADO_XM_TEMP.csv')):
        os.remove(os.path.join(ruta_salida, 'CONSOLIDADO_XM_TEMP.csv'))
        print(f"✅ Archivo eliminado: {os.path.join(ruta_salida, 'CONSOLIDADO_XM_TEMP.csv')}")
    else:
        print(f"⚠️ El archivo no existe: {os.path.join(ruta_salida, 'CONSOLIDADO_XM_TEMP.csv')}")

    cantidad = CONSOLIDADO_XM[CONSOLIDADO_XM["FECHA_FIN"].isna()].shape[0]

    print("Silenciar INFO de pandasgui")
    logging.getLogger('pandasgui').setLevel(logging.CRITICAL)

    print("Silenciar FutureWarnings")
    warnings.simplefilter(action='ignore', category=FutureWarning)

    print(f"Count of FECHA_FIN IS NULL: {cantidad}")

    print(f"✅ Data CONSOLIDADO_XM creada!")
    #show(CONSOLIDADO_XM)