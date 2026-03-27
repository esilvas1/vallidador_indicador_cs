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
import numpy

def crear_QA_TFDDREGISTRO():

    print("");#salto de linea

    ruta_base = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
    directorio_proyecto = os.path.join(ruta_base, 'ValidacionAjusteMensual')
    ruta_salida = os.path.join(directorio_proyecto, 'data')

    #Create the dataframe QA_TFDDREGISTRO
    print("create the dataframe QA_TFDDREGISTRO\n")
    from loader import cargar_csv
    QA_TFDDREGISTRO = cargar_csv("CONSOLIDADO_SP7", True)
    QA_TFDDCAUSAS_SP7 = cargar_csv("QA_TFDDCAUSAS_SP7", True)
    QA_TFDDCAUSAS_OMS = cargar_csv("QA_TFDDCAUSAS_OMS", True)
    QA_TTT2_REGISTRO = cargar_csv("QA_TTT2_REGISTRO", True)
    print("The CONSOLIDADO_SP7 dataframe information has been uploaded successfully\n")

    #Columns of the QA_TFDDREGISTRO dataframe
    print("Columns of the QA_TFDDREGISTRO dataframe: \n")
    print('KEY', 'IDE_Evento', 'IDE_Circuito', 'Elemento_Falla', 'Nodo',
           'Tipo Elemento', 'Maniobra Apertura', 'Maniobra Cierre',
           'Fecha_Desenergizacion', 'Fecha_Energizacion', 'Clientes ',
           'Descripcion_Codigo', 'Codigo', 'Area_Responsabilidad', 'Estado Evento',
           'Usuario_Creador', 'Usuario_Modificacion', 'Trafos Afectados',
           'Fecha creación Evento', 'Fecha modificación Evento', 'Borrado', 'IUA',
           'DURACION_min', 'REPORTE_MM', 'REPORTE_DD', 'CausasNoReportado',
           'ESTADO_VALIDACION\n')

    #Create the condition of filter for take all the records belong to the data
    print("Create the condition of filter for take all the records belong to the data\n")
    condicion = QA_TFDDREGISTRO['ESTADO_VALIDACION'].isin(['Reporte DD', 'Agregado MM', 'Modificado MM', 'Eliminado MM'])
    print("Condition has been created: "
          "condicion = QA_TFDDREGISTRO['ESTADO_VALIDACION'].isin(['Reporte DD', 'Agregado MM', 'Modificado MM', 'Eliminado MM')]'\n")

    #Create a new dataframe with the before condition
    print("Create a new dataframe with the before condition\n")
    QA_TFDDREGISTRO = QA_TFDDREGISTRO[condicion].copy()
    print("New filter created for QA_TFDDREGISTRO\n")

    #Format the date fields to use in operations into the code
    print("Format the date fields in datetime64 to use in operations into the code\n")
    formato = "%d/%m/%Y %H:%M:%S.%f"
    QA_TFDDREGISTRO["Fecha_Desenergizacion"] = pandas.to_datetime(QA_TFDDREGISTRO["Fecha_Desenergizacion"], errors='coerce')#, dayfirst=True)
    QA_TFDDREGISTRO["Fecha_Energizacion"] = pandas.to_datetime(QA_TFDDREGISTRO["Fecha_Energizacion"], errors='coerce') #, dayfirst=True)

    #Craete QA_TFDDREGISTRO table structure as in the database BRAE exits
    print("Create QA_TFDDREGISTRO table structure as in the database BRAE exists\n")

    print("Add columns belongs to QA_TFDDREGISTRO from BRAE\n")
    QA_TFDDREGISTRO["FDD_CODIGOEVENTO"] = QA_TFDDREGISTRO["Maniobra Apertura"]
    QA_TFDDREGISTRO["FDD_FINICIAL"] = QA_TFDDREGISTRO["Fecha_Desenergizacion"]
    QA_TFDDREGISTRO["FDD_FFINAL"] = QA_TFDDREGISTRO["Fecha_Energizacion"]
    QA_TFDDREGISTRO["FDD_CODIGOELEMENTO"] = QA_TFDDREGISTRO["Nodo"]
    QA_TFDDREGISTRO["FDD_TIPOELEMENTO"] = "Transformer"
    QA_TFDDREGISTRO["FDD_CONSUMODIA"] = "0"
    QA_TFDDREGISTRO["FDD_ENS_ELEMENTO"] = "0"
    QA_TFDDREGISTRO["FDD_ENS_EVENTO"] = "0"
    QA_TFDDREGISTRO["FDD_ENEG_EVENTO"] = "0"
    QA_TFDDREGISTRO["FDD_ENEG_ELEMENTO"] = "0"
    QA_TFDDREGISTRO["FDD_CODIGOGENERADOR"] = "0"
    QA_TFDDREGISTRO["FDD_CAUSA"] = QA_TFDDREGISTRO["Codigo"]
    QA_TFDDREGISTRO["FDD_CAUSA_CREG"] = "assingned by process"
    QA_TFDDREGISTRO["FDD_USUARIOAP"] = "assingned by process"
    QA_TFDDREGISTRO["FDD_CONTINUIDAD"] = numpy.where(QA_TFDDREGISTRO["Fecha_Energizacion"].isnull(), 'S', 'N')
    QA_TFDDREGISTRO["FDD_ESTADOREPORTE"] = "S"
    QA_TFDDREGISTRO["FDD_PUBLICADO"] = "S"
    QA_TFDDREGISTRO["FDD_RECONFIG"] = numpy.where(QA_TFDDREGISTRO["Fecha_Desenergizacion"].dt.date == QA_TFDDREGISTRO["Fecha_Energizacion"].dt.date, 'N', 'S')
    QA_TFDDREGISTRO["FDD_PERIODO_OP"] = numpy.where((QA_TFDDREGISTRO["Fecha_Desenergizacion"].dt.normalize() == QA_TFDDREGISTRO["Fecha_Energizacion"].dt.normalize()) | (QA_TFDDREGISTRO["Fecha_Energizacion"].isnull()), QA_TFDDREGISTRO["Fecha_Desenergizacion"].dt.normalize(), QA_TFDDREGISTRO["Fecha_Energizacion"].dt.normalize())
    QA_TFDDREGISTRO["FDD_FREG_APERTURA"] = ""
    QA_TFDDREGISTRO["FDD_FREG_CIERRE"] = ""
    QA_TFDDREGISTRO["FDD_FPUB_APERTURA"] = ""
    QA_TFDDREGISTRO["FDD_FPUB_CIERRE"] = ""
    QA_TFDDREGISTRO["FDD_PERIODO_TC1"] = "assingned by process" #traer de la data CONSOLIDADO_SP7
    QA_TFDDREGISTRO["FDD_TIPOCARGA"] = "DR"
    QA_TFDDREGISTRO["FDD_EXCLUSION"] = "assingned by process"
    QA_TFDDREGISTRO["FDD_CAUSA_SSPD"] = "assigned by process"
    QA_TFDDREGISTRO["FDD_AJUSTADO"] = numpy.where(QA_TFDDREGISTRO["REPORTE_MM"] == "0", "N", "S")
    QA_TFDDREGISTRO["FDD_TIPOAJUSTE"] = QA_TFDDREGISTRO["REPORTE_MM"]
    QA_TFDDREGISTRO["FDD_RADICADO"] = "NA"
    QA_TFDDREGISTRO["FDD_APROBADO"] = "NA"
    QA_TFDDREGISTRO["FDD_IUA"] = QA_TFDDREGISTRO["IUA"]

    #Delete columns that isn't belong to QA_TFDDREGISTRO from BRAE databases
    print("Delete columns that's not belongs to QA_TFDDREGISTRO from BRAE database\n")
    QA_TFDDREGISTRO.drop(['KEY', 'IDE_Evento', 'IDE_Circuito', 'Elemento_Falla\n', 'Nodo',
           'Tipo Elemento', 'Maniobra Apertura', 'Maniobra Cierre',
           'Fecha_Desenergizacion', 'Fecha_Energizacion', 'Clientes ',
           'Descripcion_Codigo', 'Codigo', 'Area_Responsabilidad', 'Estado Evento',
           'Usuario_Creador', 'Usuario_Modificacion', 'Trafos Afectados',
           'Fecha creación Evento', 'Fecha modificación Evento', 'Borrado', 'IUA',
           'DURACION_min', 'REPORTE_MM', 'REPORTE_DD', 'CausasNoReportado',
           'ESTADO_VALIDACION'], axis = 1, inplace = True)

    #Assignment of values corresponding to the causes CREG (like a BUSCARV on Excel)
    QA_TFDDREGISTRO['FDD_CAUSA_CREG'] = QA_TFDDREGISTRO['FDD_CAUSA'].map(QA_TFDDCAUSAS_SP7.set_index('FDD_CAUSA_SP7')['FDD_CAUSA_CREG']).fillna('#N/A')

    #Assignment of values corresponding to the causes SSPD (like a BUSCARV on Excel)
    QA_TFDDREGISTRO['FDD_CAUSA_SSPD'] = QA_TFDDREGISTRO['FDD_CAUSA'].map(QA_TFDDCAUSAS_SP7.set_index('FDD_CAUSA_SP7')['FDD_CAUSA_SSPD']).fillna('0')

    #Assignment of values corresponding to the exclusions (like a BUSCARV on Excel), first convert the values in unique option
    mapping = (
        QA_TFDDCAUSAS_OMS.groupby('FDC_CAUSA_015')['FDC_EXCLUSION']
        .apply(lambda x: '; '.join(map(str, x.unique())))
    )
    QA_TFDDREGISTRO['FDD_EXCLUSION'] = QA_TFDDREGISTRO['FDD_CAUSA_CREG'].map(mapping).fillna('#N/A')

    na_count = (QA_TFDDREGISTRO['FDD_EXCLUSION'] == '#N/A').sum()
    print(f"Total rows with '#N/A' in FDD_EXCLUSION: {na_count}")

    #Assingnment of values corresponding to the FDD_PERIODO_TC1 column
    # Convert each date to the first day of its month
    # Count occurrences per month
    # Get the month with the most repetitions
    QA_TFDDREGISTRO['MES_INICIAL'] = QA_TFDDREGISTRO['FDD_FINICIAL'].dt.to_period('M').dt.to_timestamp()
    conteo_meses = QA_TFDDREGISTRO['MES_INICIAL'].value_counts()
    mes_mas_frecuente = conteo_meses.idxmax()
    QA_TFDDREGISTRO['FDD_PERIODO_TC1'] = mes_mas_frecuente.strftime('%Y%m')
    QA_TFDDREGISTRO.drop(columns=['MES_INICIAL'], inplace=True)

    #Assing to the FDD_USUARIOAP column the values corresponding to the public lighting
    mapping_AP = (
        QA_TTT2_REGISTRO.groupby('TT2_CODIGOELEMENTO')['TT2_CODE_CALP']
        .apply(lambda x: '; '.join(map(str, x.unique())))
    )
    QA_TFDDREGISTRO['FDD_USUARIOAP'] = QA_TFDDREGISTRO['FDD_CODIGOELEMENTO'].map(mapping_AP).fillna('N')

    QA_TFDDREGISTRO['FDD_USUARIOAP'] = QA_TFDDREGISTRO['FDD_USUARIOAP'].apply(
        lambda x: 'S' if isinstance(x, str) and x.startswith('CALP') else 'N'
    )

    #Assign to the FDD_CAUSA_SSPD column the cause 1 corresponding to the events minors than 3 minutes
    # Calcular duración en minutos
    # Crear condición para actualizar
    # Asignar valor 1 donde se cumpla la condición
    duracion_min = (QA_TFDDREGISTRO["FDD_FFINAL"] - QA_TFDDREGISTRO["FDD_FINICIAL"]).dt.total_seconds() / 60
    #QA_TFDDREGISTRO["DURACION"] = duracion_min
    condicion = (QA_TFDDREGISTRO["FDD_CAUSA_SSPD"] == '0') & (duracion_min <= 3)
    QA_TFDDREGISTRO.loc[condicion, "FDD_CAUSA_SSPD"] = '1'

    #Remove duplicates
    QA_TFDDREGISTRO.drop_duplicates(inplace=True)

    # Crear el DataFrame QA_TFDDREGISTRO_ELMINAR con los registros donde FDD_TIPOAJUSTE == 3
    QA_TFDDREGISTRO_ELIMINAR = QA_TFDDREGISTRO[QA_TFDDREGISTRO['FDD_TIPOAJUSTE'] == '3'].copy()

    # Crear el DataFrame QA_TFDDREGISTRO_AGREGAR con el resto de registros
    QA_TFDDREGISTRO_AGREGAR = QA_TFDDREGISTRO[QA_TFDDREGISTRO['FDD_TIPOAJUSTE'] != '3'].copy()

    #Connecting to the database for extract the datasets from database itself
    #Perform the insertion into database on the QA_TFDDREGISTRO dataset that has been created

    # Obtener el periodo desde el DataFrame
    if 'FDD_PERIODO_TC1' not in QA_TFDDREGISTRO.columns:
        raise ValueError("El DataFrame no contiene la columna 'FDD_PERIODO_TC1'")

    # Extraer el periodo (asume que todos los valores son iguales)
    periodo = QA_TFDDREGISTRO['FDD_PERIODO_TC1'].iloc[0]

    from conexion import open_conexion
    from sqlalchemy import text

    # Abre la conexión
    conn, engine = open_conexion()

    # Consultar si ya existen datos para ese periodo
    count_result = conn.execute(
        text(f"SELECT COUNT(1) FROM QA_TFDDREGISTRO WHERE FDD_PERIODO_TC1 = :periodo"),
        {"periodo": periodo}
    ).scalar()

    if count_result > 0:
        print(f"⚠️ Ya existen {count_result} registros con FDD_PERIODO_TC1 = {periodo}, se eliminarán...")
        conn.execute(
            text(f"DELETE FROM QA_TFDDREGISTRO WHERE FDD_PERIODO_TC1 = :periodo"),
            {"periodo": periodo}
        )
        conn.commit()

        conn.execute(
            text(f"DELETE FROM QA_TFDDELIMINADOS WHERE FDD_PERIODO_TC1 = :periodo"),
            {"periodo": periodo}
        )
        conn.commit()

        print("🗑️ Registros anteriores eliminados.")

    # Insertar nuevos datos

    if engine is not None:
        # Inserta los datos en la tabla QA_TFDDREGISTRO (asumiendo que ya existe)
        QA_TFDDREGISTRO_AGREGAR.to_sql(
            name='qa_tfddregistro',
            con=engine,
            if_exists='append',  # Usa 'replace' para eliminar e insertar de nuevo
            index=False
        )
        QA_TFDDREGISTRO_ELIMINAR.to_sql(
            name='qa_tfddeliminados',
            con=engine,
            if_exists='append',  # Usa 'replace' para eliminar e insertar de nuevo
            index=False
        )
        print("✅ Datos insertados correctamente en QA_TFDDREGISTRO")
        conn.close()
    else:
        print("❌ No se pudo establecer conexión con la base de datos")

    QA_TFDDREGISTRO.to_csv(os.path.join(ruta_salida, 'QA_TFDDREGISTRO.csv'), index=False)
    print("FINALIZADO")

    #show(QA_TFDDREGISTRO)
