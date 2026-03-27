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
import tkinter as tk
from tkinter import messagebox
import tempfile
from multiprocessing import Process

def lanzar_pandasgui(path_csv):
    df = pandas.read_csv(path_csv, dtype=str)
    show(df)

def validar_CONSOLIDADO_SP7():

    ruta_base = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
    directorio_proyecto = os.path.join(ruta_base, 'ValidacionAjusteMensual')
    ruta_salida = os.path.join(directorio_proyecto, 'data')

    print("crear el dataframe REPORTE_SP7")
    from loader import cargar_csv
    REPORTE_SP7 = cargar_csv("CONSOLIDADO_SP7", True)
    CONSOLIDADO_QE = cargar_csv("CONSOLIDADO_QE", True)

    print("Verificacion de validación existente")

    if "ESTADO_VALIDACION" in REPORTE_SP7.columns:
        print("Columna encontrada. Procediendo con el análisis...")
        continuar = messagebox.askyesno("Validación SP7", "¿Ya existe una validacíon, "
                                                        "desea consultarlos?")
        if not continuar:
            print("🚫 Proceso cancelado")
            return

        print("Cantidad de registros: ", len(REPORTE_SP7))
        vista_SP7 = REPORTE_SP7[["ESTADO_VALIDACION"
            , "Codigo"
            , "Usuario_Creador"
            , "Usuario_Modificacion"
            , "Borrado"
            , "REPORTE_MM"
            , "REPORTE_DD"
            , "CausasNoReportado"]]
        report = sv.analyze(vista_SP7)
        report.show_html("reporte_df.html")  # Se abrirá automáticamente en el navegador

        PENDIENTES_NA = REPORTE_SP7[REPORTE_SP7["ESTADO_VALIDACION"] == "sin definir"]
        warnings.simplefilter(action='ignore', category=FutureWarning)

        temp_file = tempfile.NamedTemporaryFile(suffix=".csv", delete=False)
        PENDIENTES_NA.to_csv(temp_file.name, index=False)
        Process(target=lanzar_pandasgui, args=(temp_file.name,)).start()
        return


    print("*******************************")
    print(REPORTE_SP7["Fecha_Desenergizacion"].astype(str).unique()[:1000])

    print("Validacion SP7")
    print("Agregar columna de VALIDACION")
    REPORTE_SP7["ESTADO_VALIDACION"] = "sin definir"

    print("Marcar los eventos reportados en el formato diario")
    REPORTE_SP7.loc[
        (REPORTE_SP7["REPORTE_DD"] == '1') & (REPORTE_SP7["ESTADO_VALIDACION"] == "sin definir"), #condicion
        "ESTADO_VALIDACION" #columna a modificar
    ] = "Reporte DD" #valor a colocar

    print("Marcar los eventos agregados en el foramto ajuste")
    REPORTE_SP7.loc[
        (REPORTE_SP7["REPORTE_MM"] == '1') & (REPORTE_SP7["REPORTE_DD"] == '0'), #condicion
        "ESTADO_VALIDACION" #columna a modificar
    ] = "Agregado MM" #valor a colocar

    print("Marcar los eventos modificados en el foramto ajuste")
    REPORTE_SP7.loc[
        (REPORTE_SP7["REPORTE_MM"] == '2') & (REPORTE_SP7["REPORTE_DD"] == '1'), #condicion
        "ESTADO_VALIDACION" #columna a modificar
    ] = "Modificado MM" #valor a colocar

    print("Marcar los eventos modificados mes anterior en el foramto ajuste")
    REPORTE_SP7.loc[
        (REPORTE_SP7["REPORTE_MM"] == '2') & (REPORTE_SP7["REPORTE_DD"] == '0'), #condicion
        "ESTADO_VALIDACION" #columna a modificar
    ] = "Modificado MM - mes anterior" #valor a colocar

    print("Marcar los eventos eliminados en el foramto ajuste")
    REPORTE_SP7.loc[
        (REPORTE_SP7["REPORTE_MM"] == '3') & (REPORTE_SP7["REPORTE_DD"] == '1'), #condicion
        "ESTADO_VALIDACION" #columna a modificar
    ] = "Eliminado MM" #valor a colocar

    print("Marcar los eventos de efecto borrado")
    REPORTE_SP7.loc[
        (REPORTE_SP7["Borrado"] == "Y") & (REPORTE_SP7["ESTADO_VALIDACION"] == "sin definir"), #condicion
        "ESTADO_VALIDACION" #columna a modificar
    ] = "Efecto borrado" #valor a colocar

    print("Marcar los eventos de efecto cero")
    REPORTE_SP7.loc[
        (REPORTE_SP7["Trafos Afectados"] == '0') & (REPORTE_SP7["ESTADO_VALIDACION"] == "sin definir"), #condicion
        "ESTADO_VALIDACION" #columna a modificar
    ] = "Evento sin efecto" #valor a colocar

    print("Marcar los eventos sin causa asignada")
    REPORTE_SP7.loc[
        (REPORTE_SP7["Codigo"].isna()) & (REPORTE_SP7["ESTADO_VALIDACION"] == "sin definir"), #condicion
        "ESTADO_VALIDACION" #columna a modificar
    ] = "Evento sin causa" #valor a colocar

    print("Marcar los eventos con duracion cero")
    REPORTE_SP7.loc[
        (REPORTE_SP7["DURACION_min"] == '0') & (REPORTE_SP7["ESTADO_VALIDACION"] == "sin definir"), #condicion o filtro
        "ESTADO_VALIDACION" #columna a modificar
    ] = "Evento con duración cero" #valor a colocar

    print("Convertir las fechas en el DataFrame original")
    formato = "%d/%m/%Y %H:%M:%S.%f"
    REPORTE_SP7["Fecha_Desenergizacion"] = pandas.to_datetime(REPORTE_SP7["Fecha_Desenergizacion"], errors="coerce", format = formato, dayfirst=True)
    REPORTE_SP7["Fecha_Energizacion"] = pandas.to_datetime(REPORTE_SP7["Fecha_Energizacion"], errors="coerce", format = formato, dayfirst=True)

    print("Filtrar registros donde el mes y año coinciden")
    coinciden = REPORTE_SP7[
        (REPORTE_SP7["Fecha_Desenergizacion"].dt.month == REPORTE_SP7["Fecha_Energizacion"].dt.month) &
        (REPORTE_SP7["Fecha_Desenergizacion"].dt.year == REPORTE_SP7["Fecha_Energizacion"].dt.year)
        ]

    print("Extraer año y mes de la fecha (puedes usar cualquiera de las dos porque coinciden")
    month_min = coinciden["Fecha_Desenergizacion"].dt.month.min()
    print('month_min: ' , month_min)
    month_max = coinciden["Fecha_Desenergizacion"].dt.month.max()
    print('month_max: ' , month_max)
    year = coinciden["Fecha_Desenergizacion"].dt.year.min()
    print('year: ' , year)

    if month_min == 1 and month_max == 12:
        month = 12
    else:
        month = month_min
    print('month: ', month)

    print("Marcar los eventos de solo cierres")
    REPORTE_SP7.loc[
        (REPORTE_SP7["Fecha_Desenergizacion"].dt.month <= month - 1) &
        (REPORTE_SP7["Fecha_Desenergizacion"].dt.year <= year) &
        (REPORTE_SP7["ESTADO_VALIDACION"] == "sin definir"), #condicion
        "ESTADO_VALIDACION" #columna a modificar
    ] = "Cierres de eventos del mes anterior" #valor a colocar

    print("Visualiza de forma completa en pandasgui las fechas sin omitir ceros")
    REPORTE_SP7["Fecha_Desenergizacion"] = REPORTE_SP7["Fecha_Desenergizacion"].dt.strftime("%Y-%m-%d %H:%M:%S.%f")
    REPORTE_SP7["Fecha_Energizacion"] = REPORTE_SP7["Fecha_Energizacion"].dt.strftime("%Y-%m-%d %H:%M:%S.%f")

    print("Reemplazar valores nulos en la columna CausasNoReportado con '0'")
    REPORTE_SP7["CausasNoReportado"] = REPORTE_SP7["CausasNoReportado"].fillna('NA')

    print("Marcar los registros de no_reportados en la columna ESATDO_VALIDACION")
    REPORTE_SP7.loc[
        (REPORTE_SP7["CausasNoReportado"] != 'NA') & (REPORTE_SP7["ESTADO_VALIDACION"] == "sin definir"), #condicion
        "ESTADO_VALIDACION" #columna a modificar
    ] = REPORTE_SP7["CausasNoReportado"] #valor a colocar

    print("Marcar los registros de con cero usuarios en el transformador afectado - ESATDO_VALIDACION")
    REPORTE_SP7.loc[
        (REPORTE_SP7["Clientes "] == '0') & (REPORTE_SP7["ESTADO_VALIDACION"] == "sin definir"), #condicion
        "ESTADO_VALIDACION" #columna a modificar
    ] = "Transformador sin usuarios" #valor a colocar

    print("Encontrar maxima fecha de inicio de reporte del CONSOLIDADO_QE")

    print("Se rectifica que la FECHA_INI sea datetime")
    CONSOLIDADO_QE['FECHA_INI'] = pandas.to_datetime(CONSOLIDADO_QE['FECHA_INI'], errors='coerce', dayfirst=True)

    print("Crear columna solo con fecha (pero conservar tipo datetime)")
    CONSOLIDADO_QE['Solo_Fecha'] = CONSOLIDADO_QE['FECHA_INI'].dt.normalize()

    print("Eliminar fechas nulas antes de buscar la máxima")
    fechas_validas = CONSOLIDADO_QE['Solo_Fecha'].dropna()

    print("Obtener fecha máxima (tipo datetime sin hora)")
    fecha_maxima = fechas_validas.max()

    print("Fecha máxima (sólo día):", fecha_maxima)

    print("Marcar los eventos que se encuentren despues de la fecha maxima reportada en CONSOLIDADO_SP7")
    print("Duplica la columna Fecha_Desenergizacion")
    REPORTE_SP7["Fecha_Desenergizacion_2"] = REPORTE_SP7["Fecha_Desenergizacion"]

    REPORTE_SP7["Fecha_Desenergizacion_2"] = pandas.to_datetime(REPORTE_SP7["Fecha_Desenergizacion_2"], errors="coerce")#, dayfirst=True)

    cantidad_nat = REPORTE_SP7["Fecha_Desenergizacion_2"].isna().sum()
    print(f"Cantidad de valores NaT en 'Fecha_Desenergizacion_2': {cantidad_nat}")

    print("****Fecha máxima:", fecha_maxima)
    print("****Fecha máxima + 1 día:", fecha_maxima + pandas.Timedelta(days=1))

    print("Fecha mayor a fecha máxima + 1 día:",
          (REPORTE_SP7["Fecha_Desenergizacion_2"] > (fecha_maxima + pandas.Timedelta(days=1))).sum())

    print('ESTADO_VALIDACION == "sin definir":',
          (REPORTE_SP7["ESTADO_VALIDACION"] == "sin definir").sum())

    print("Fecha máxima en REPORTE_SP7:", REPORTE_SP7["Fecha_Desenergizacion_2"].max())

    print(REPORTE_SP7["Fecha_Desenergizacion_2"].head(10))

    fechas_invalidas = REPORTE_SP7[
        ~REPORTE_SP7["Fecha_Desenergizacion_2"].astype(str).str.match(r"\d{2}/\d{2}/\d{4}")  # ajusta al formato real
    ]

    print("Fechas potencialmente mal formateadas:")
    print(fechas_invalidas["Fecha_Desenergizacion_2"].unique())
    
    REPORTE_SP7.loc[
        (REPORTE_SP7["Fecha_Desenergizacion_2"] > (fecha_maxima )) & #+ pandas.Timedelta(days=1)
        (REPORTE_SP7["ESTADO_VALIDACION"] == "sin definir"),
        "ESTADO_VALIDACION"
    ] = "Eventos aun no reportados - 36 hrs" 

    condicion = (
            (REPORTE_SP7["Fecha_Desenergizacion_2"] > (fecha_maxima + pandas.Timedelta(days=1))) &
            (REPORTE_SP7["ESTADO_VALIDACION"] == "sin definir")
            )

    filas_afectadas = condicion.sum()
    print("Filas que serán actualizadas - 36 horas:", filas_afectadas)

    REPORTE_SP7.loc[condicion, "ESTADO_VALIDACION"] = "Eventos aun no reportados - 36 hrs"

    print("Eliminacion de la columna Fecha_Desenergizacion_2")
    REPORTE_SP7 = REPORTE_SP7.drop(columns=["Fecha_Desenergizacion_2"])

    print("Crear CONSOLIDADO_SP7 en csv")
    REPORTE_SP7.to_csv(os.path.join(ruta_salida, 'CONSOLIDADO_SP7.csv'), index=False)

    print("Mostar por consola cantidad pendiente de validacion")
    cantidad = (REPORTE_SP7["ESTADO_VALIDACION"] == "sin definir").sum()
    print(f"⚠️ Existen {cantidad} registros pendientes por validar.")


    print(REPORTE_SP7.columns)
    print("Silenciar INFO de pandasgui")
    logging.getLogger('pandasgui').setLevel(logging.CRITICAL)
    print("Silenciar FutureWarnings")
    warnings.simplefilter(action='ignore', category=FutureWarning)

    print(f"✅ Data CONSOLIDADO_SP7 validada!")

    print("Cantidad de registros: ", len(REPORTE_SP7))
    print("Selecciona los campos a mostrar graficamente en el navegador")
    vista_SP7 = REPORTE_SP7[["ESTADO_VALIDACION"
        #,"Codigo"
        #,"Usuario_Creador"
        #,"Usuario_Modificacion"
        #,"Borrado"
        #,"REPORTE_MM"
        #,"REPORTE_DD"
        #,"CausasNoReportado"
        ]]
    report = sv.analyze(vista_SP7)
    report.show_html("reporte_df.html")  # Se abrirá automáticamente en el navegador

    PENDIENTES_NA = REPORTE_SP7[REPORTE_SP7["ESTADO_VALIDACION"] == "sin definir"]
    warnings.simplefilter(action='ignore', category=FutureWarning)

    temp_file = tempfile.NamedTemporaryFile(suffix=".csv", delete=False)
    PENDIENTES_NA.to_csv(temp_file.name, index=False)
    Process(target=lanzar_pandasgui, args=(temp_file.name,)).start()

def validar_CONSOLIDADO_QE():
    print("Validacion QEnergía")

    ruta_base = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
    directorio_proyecto = os.path.join(ruta_base, 'ValidacionAjusteMensual')
    ruta_salida = os.path.join(directorio_proyecto, 'data')

    print("crear el dataframe CONSOLIDADO_SP7 y CONSOLIDADO_QE")
    from loader import cargar_csv
    CONSOLIDADO_SP7 = cargar_csv("CONSOLIDADO_SP7", True)
    CONSOLIDADO_QE = cargar_csv("CONSOLIDADO_QE", True)

    print("Verificacion de validación existente")

    """if "ESTADO_VALIDACION" in CONSOLIDADO_QE.columns:
        print("Columna encontrada. Procediendo con el análisis...")
        continuar = messagebox.askyesno("Validación QE", "¿Ya existe una validacíon, "
                                                          "desea consultarlos?")
        if not continuar:
            print("🚫 Proceso cancelado")
            return

        print("Cantidad de registros: ", len(CONSOLIDADO_QE))
        report = sv.analyze(CONSOLIDADO_QE)
        report.show_html("reporte_df.html")  # Se abrirá automáticamente en el navegador

        PENDIENTES_NA = CONSOLIDADO_QE[CONSOLIDADO_QE["ESTADO_VALIDACION"] == "sin definir"]
        warnings.simplefilter(action='ignore', category=FutureWarning)

        temp_file = tempfile.NamedTemporaryFile(suffix=".csv", delete=False)
        PENDIENTES_NA.to_csv(temp_file.name, index=False)
        Process(target=lanzar_pandasgui, args=(temp_file.name,)).start()
        return
    """

    print("*******************************")
    print(CONSOLIDADO_QE["FECHA_INI"].astype(str).unique()[:1000])

    print("campos de la tabla CONSOLIDADO_QE: "
          "KEY"
          ",CODIGO_EVENTO"
          ",FECHA_INI"
          ",FECHA_FIN"
          ",CODIGO_ELEMENTO"
          ",TIPO_ELEMENTO"
          ",CAUSA_CREG"
          ",ESTADO_EVENTO"
          ",ZNI"
          ",AG"
          ",AP")

    print("Validacion QE")
    print("Agregar columna de VALIDACION")
    print("BUSCARV o LEFT OUTER JOIN para traer ESTADO_VALIDACION desde CONSOLIDADO_SP7 a CONSOLIDADO_QE")
    CONSOLIDADO_QE = CONSOLIDADO_QE.merge(
        CONSOLIDADO_SP7[["KEY", "ESTADO_VALIDACION"]],
        on="KEY",
        how="left"
    )
    print("Cambio de la columna de ESTADO_VALIDACION a ESTADO_REPORTE")
    CONSOLIDADO_QE.rename(columns={"ESTADO_VALIDACION" : "ESTADO_REPORTE"}, inplace=True)

    print("imprime las columnas existentes de CONSOLIDADO_QE")
    print(CONSOLIDADO_QE.columns)

    print("Los valores tomados de la columna ESTADO_VALIDACION son: ")
    print(CONSOLIDADO_QE["ESTADO_REPORTE"].unique())

    print("Devuelve los valores con la cantidad de ocurrencia de la columna ESTADO_REPORTE del df CONSOLIDADO_QE: ")
    print(CONSOLIDADO_QE["ESTADO_REPORTE"].value_counts())

    print("Los campos del CONSOLIDADO_SP7 son: ")
    print(CONSOLIDADO_SP7.columns)

    print("BUSCARV o LEFT OUTER JOIN para traer los campos FECHA_INI, FECHA_FIN, CAUSA_CREG desde "
          "CONSOLIDADO_SP7 hacia CONSOLIDADO_QE: ")
    CONSOLIDADO_QE = CONSOLIDADO_QE.merge(
        CONSOLIDADO_SP7[["KEY", "Fecha_Desenergizacion", "Fecha_Energizacion"]],
        on="KEY",
        how="left"
    )

    print("Mostrar los primeros 10 registros de CONSOLIDADO_QE despues de la operacion")
    print(CONSOLIDADO_QE.head(10))


    print("Creacion de la columna ESTADO_VALIDACION")
    CONSOLIDADO_QE["ESTADO_VALIDACION"] = "Sin definir"

    print(CONSOLIDADO_QE.head(10))

    print("Cantidad del campo ESTADO_VALIDACION: ")
    print(CONSOLIDADO_QE["ESTADO_VALIDACION"].value_counts())

    #comparacion de fechas para el campo de fecha de apertura
    print("Igualar las fechas de comparacion a un solo formato, teniendo en cuenta la naturaleza de cada una")

    CONSOLIDADO_QE["FECHA_INI"] = pandas.to_datetime(
        CONSOLIDADO_QE["FECHA_INI"], errors="coerce", dayfirst=False, format = "%d/%m/%Y %H:%M:%S.%f")

    print("genera un formato personalizdo al campo de fecha")
    CONSOLIDADO_QE["FECHA_INI"] = CONSOLIDADO_QE["FECHA_INI"].dt.strftime("%d/%m/%Y %H:%M:%S.%f")

    CONSOLIDADO_QE["Fecha_Desenergizacion"] = pandas.to_datetime(
        CONSOLIDADO_QE["Fecha_Desenergizacion"], errors="coerce", dayfirst=True)
    print("genera un formato personalizdo al campo de fecha")
    CONSOLIDADO_QE["Fecha_Desenergizacion"] = CONSOLIDADO_QE["Fecha_Desenergizacion"].dt.strftime("%d/%m/%Y %H:%M:%S.%f")

    pandas.set_option('display.max_rows', 100)
    print(CONSOLIDADO_QE[["FECHA_INI", "Fecha_Desenergizacion", "ESTADO_VALIDACION"]].head(100))


    CONSOLIDADO_QE.loc[
        (CONSOLIDADO_QE["ESTADO_REPORTE"] == "Reporte DD") &
        (CONSOLIDADO_QE["FECHA_INI"] != CONSOLIDADO_QE["Fecha_Desenergizacion"]
         ), #condiciones
        "ESTADO_VALIDACION" #columna a modificar
    ] = "Diferencia en la fecha de apertura" #valor a colocar

    print(CONSOLIDADO_QE["ESTADO_VALIDACION"].value_counts())

    """
    #comparacion de fechas para el campo de fechas de cierre
    print("Comparar que las columnas de fechas sean exactamente las mismas para todos los eventos o registros que "
          "se encuentran con la casilla ESTADO_REPORTE = 'REPORTE DD'")

    CONSOLIDADO_QE["FECHA_FIN"] = pandas.to_datetime(
        CONSOLIDADO_QE["FECHA_FIN"], errors="coerce", dayfirst=False, format = "%d/%m/%Y %H:%M:%S.%f")

    CONSOLIDADO_QE["Fecha_Eenergizacion"] = pandas.to_datetime(
        CONSOLIDADO_QE["Fecha_Energizacion"], errors="coerce", dayfirst=True, format = "%d/%m/%Y %H:%M:%S.%f")

    pandas.set_option('display.max_rows', 1000)
    print(CONSOLIDADO_QE[["FECHA_FIN", "Fecha_Energizacion", "ESTADO_VALIDACION"]].head(1000))
    
    CONSOLIDADO_QE.loc[
        (CONSOLIDADO_QE["ESTADO_REPORTE"] == "Reporte DD") & (CONSOLIDADO_QE["FECHA_FIN"] != CONSOLIDADO_QE["Fecha_Energizacion"]), #condicion
        "ESTADO_VALIDACION" #columna a modificar
    ] = "Diferencia en la fecha de cierre" #valor a colocar
    
    print(CONSOLIDADO_QE["ESTADO_VALIDACION"].value_counts())
    

    print("Crear CONSOLIDADO_QE en csv")
    CONSOLIDADO_QE.to_csv(os.path.join(ruta_salida, 'CONSOLIDADO_QE.csv'), index=False)

    print("Mostar por consola cantidad de errores de validacion")
    cantidad = (CONSOLIDADO_QE["ESTADO_VALIDACION"] != "sin definir").sum()
    print(f"⚠️ Existen {cantidad} registros con errores en la validación.")

    print(CONSOLIDADO_QE.columns)
    print("Silenciar INFO de pandasgui")
    logging.getLogger('pandasgui').setLevel(logging.CRITICAL)
    print("Silenciar FutureWarnings")
    warnings.simplefilter(action='ignore', category=FutureWarning)

    print(f"✅ Data CONSOLIDADO_QE validada!")

    print("Cantidad de registros: ", len(CONSOLIDADO_QE))
    report = sv.analyze(CONSOLIDADO_QE)
    report.show_html("reporte_df.html")  # Se abrirá automáticamente en el navegador

    PENDIENTES_NA = CONSOLIDADO_QE[CONSOLIDADO_QE["ESTADO_VALIDACION"] == "sin definir"]
    warnings.simplefilter(action='ignore', category=FutureWarning)

    temp_file = tempfile.NamedTemporaryFile(suffix=".csv", delete=False)
    PENDIENTES_NA.to_csv(temp_file.name, index=False)
    Process(target=lanzar_pandasgui, args=(temp_file.name,)).start()
    """

def validar_CONSOLIDADO_XM():
    print("validacion XM")