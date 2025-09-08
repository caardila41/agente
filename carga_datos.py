import os
import pandas as pd
import pyodbc
from dotenv import load_dotenv

# Cargar variables de entorno (p. ej., credenciales de la base de datos si son necesarias)
load_dotenv()

def fetch_adventureworks_data() -> pd.DataFrame:
    """
    Se conecta a la base de datos local AdventureWorks 2022,
    ejecuta una consulta predefinida y devuelve los datos como un DataFrame de pandas.
    """
    # Configuración de la conexión a SQL Server
    # Asegúrate de que el servicio SQL Server esté en ejecución y que el nombre del servidor sea correcto.
    # Para la autenticación de Windows, 'Trusted_Connection=yes' es suficiente.
    server = 'localhost\\SQLEXPRESS' # Cambia esto por el nombre de tu instancia de SQL Server
    database = 'AdventureWorks2022'
    conn_str = f'DRIVER={{ODBC Driver 17 for SQL Server}};SERVER={server};DATABASE={database};Trusted_Connection=yes;'

    try:
        cnxn = pyodbc.connect(conn_str)
        print("Conexión a la base de datos exitosa.")

        # Consulta predefinida para obtener datos de ventas, productos y clientes
        query = """
        SELECT
            soh.OrderDate,
            p.Name AS ProductName,
            pc.Name AS ProductCategory,
            ps.Name AS ProductSubcategory,
            p.Color,
            p.Size,
            sod.OrderQty,
            sod.UnitPrice,
            sod.LineTotal,
            cr.Name AS Country
        FROM Sales.SalesOrderHeader soh
        JOIN Sales.SalesOrderDetail sod ON soh.SalesOrderID = sod.SalesOrderID
        JOIN Production.Product p ON sod.ProductID = p.ProductID
        JOIN Production.ProductSubcategory ps ON p.ProductSubcategoryID = ps.ProductSubcategoryID
        JOIN Production.ProductCategory pc ON ps.ProductCategoryID = pc.ProductCategoryID
        JOIN Sales.SalesTerritory st ON soh.TerritoryID = st.TerritoryID
        JOIN Person.CountryRegion cr ON st.CountryRegionCode = cr.CountryRegionCode
        """

        df = pd.read_sql(query, cnxn)
        
        # Preprocesamiento básico de datos
        # Convertir solo la columna OrderDate a datetime
        df['OrderDate'] = pd.to_datetime(df['OrderDate'])
        df['OrderYear'] = df['OrderDate'].dt.year
        df['OrderMonth'] = df['OrderDate'].dt.month
        
        print(f"Datos cargados exitosamente. Total de registros: {len(df)}")
        return df

    except pyodbc.Error as ex:
        sqlstate = ex.args
        print(f"Error de conexión o consulta a la base de datos: {sqlstate}")
        return pd.DataFrame() # Devuelve un DataFrame vacío en caso de error
    finally:
        if 'cnxn' in locals() and cnxn:
            cnxn.close()
            print("Conexión a la base de datos cerrada.")

# Cargar los datos una vez al inicio de la aplicación
main_dataframe = fetch_adventureworks_data()

if __name__ == "__main__":
    main_dataframe = fetch_adventureworks_data()
    print(main_dataframe.head())