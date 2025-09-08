

import pandas as pd
import numpy as np

def query_sales_data(dataframe: pd.DataFrame, filters: dict) -> str:
    """
    Filtra un DataFrame de ventas basado en un diccionario de filtros.

    Args:
        dataframe: El DataFrame principal de pandas que contiene los datos de ventas.
        filters: Un diccionario donde las claves son nombres de columnas y los valores son
                 los valores por los que filtrar.
                 Ejemplo: {'ProductCategory': 'Bikes', 'Color': 'Black', 'OrderYear': 2021}

    Returns:
        Una cadena de texto con los resultados del filtrado, ya sea un resumen o
        los datos en formato Markdown. Devuelve un mensaje si no se encuentran resultados.
    """
    if dataframe.empty:
        return "Error: El DataFrame de datos no está disponible."

    query_parts = []
    for key, value in filters.items():
        if key not in dataframe.columns:
            return f"Error: La columna de filtro '{key}' no existe."
        
        # Escapar comillas simples en los valores de cadena para la consulta
        if isinstance(value, str):
            value_escaped = value.replace("'", "\\'")
            query_parts.append(f"`{key}` == '{value_escaped}'")
        elif isinstance(value, (int, float)):
            query_parts.append(f"`{key}` == {value}")

    if not query_parts:
        return "No se proporcionaron filtros válidos. Por favor, especifique qué buscar."

    query_str = " & ".join(query_parts)
    
    try:
        filtered_df = dataframe.query(query_str)

        if filtered_df.empty:
            return "No se encontraron registros que coincidan con los filtros proporcionados."

        # Devolver un resumen y una muestra de los datos
        summary = f"Se encontraron {len(filtered_df)} registros.\n"
        summary += f"Total de unidades vendidas: {filtered_df['OrderQty'].sum()}\n"
        summary += f"Ingresos totales: ${filtered_df['LineTotal'].sum():.2f}\n\n"
        summary += "Muestra de datos:\n"
        summary += filtered_df.head(5).to_markdown(index=False)
        
        return summary

    except Exception as e:
        return f"Se produjo un error al filtrar los datos: {e}"


def analyze_products_by_metric(dataframe: pd.DataFrame, metric: str, top_n: int = 5) -> str:
    """
    Analiza los productos para encontrar los mejores según una métrica específica (ganancias o volumen de ventas).

    Args:
        dataframe: El DataFrame principal de pandas.
        metric: La métrica para analizar. Acepta 'ganancias' o 'volumen'.
        top_n: El número de productos a devolver.

    Returns:
        Una cadena de texto con la lista de los productos principales en formato Markdown.
    """
    if dataframe.empty:
        return "Error: El DataFrame de datos no está disponible."

    if metric == 'ganancias':
        # Agrupar por nombre de producto y sumar el total de la línea (ingresos)
        # Asegurarse de que LineTotal sea numérico
        if 'LineTotal' not in dataframe.columns:
            return "Error: La columna 'LineTotal' no está disponible para calcular ganancias."
        
        # Convertir LineTotal a numérico si no lo es
        dataframe_copy = dataframe.copy()
        dataframe_copy['LineTotal'] = pd.to_numeric(dataframe_copy['LineTotal'], errors='coerce')
        
        # Filtrar filas donde LineTotal no sea NaN
        valid_data = dataframe_copy.dropna(subset=['LineTotal'])
        
        if valid_data.empty:
            return "Error: No hay datos válidos de ingresos para analizar."
        
        analysis_df = valid_data.groupby('ProductName')['LineTotal'].sum().reset_index()
        analysis_df = analysis_df.sort_values(by='LineTotal', ascending=False)
        title = f"Top {top_n} Productos por Ganancias (Ingresos Totales)"
    elif metric == 'volumen':
        # Agrupar por nombre de producto y sumar la cantidad de pedidos
        analysis_df = dataframe.groupby('ProductName')['OrderQty'].sum().reset_index()
        analysis_df = analysis_df.sort_values(by='OrderQty', ascending=False)
        title = f"Top {top_n} Productos por Volumen de Ventas"
    else:
        return f"Error: Métrica '{metric}' no válida. Por favor, use 'ganancias' o 'volumen'."

    if analysis_df.empty:
        return "No se pudieron analizar los productos."

    result = f"{title}:\n"
    result += analysis_df.head(top_n).to_markdown(index=False)
    return result


def analyze_sales_trends(dataframe: pd.DataFrame, time_period: str = 'year', metric: str = 'revenue') -> str:
    """
    Analiza las tendencias de ventas a lo largo del tiempo.
    
    Args:
        dataframe: El DataFrame principal de pandas.
        time_period: Período de tiempo ('year', 'month', 'quarter').
        metric: Métrica a analizar ('revenue', 'volume', 'orders').
    
    Returns:
        Una cadena de texto con el análisis de tendencias.
    """
    if dataframe.empty:
        return "Error: El DataFrame de datos no está disponible."
    
    try:
        # Asegurarse de que OrderDate sea datetime
        df_copy = dataframe.copy()
        df_copy['OrderDate'] = pd.to_datetime(df_copy['OrderDate'])
        
        if time_period == 'year':
            df_copy['TimeGroup'] = df_copy['OrderDate'].dt.year
        elif time_period == 'month':
            df_copy['TimeGroup'] = df_copy['OrderDate'].dt.to_period('M')
        elif time_period == 'quarter':
            df_copy['TimeGroup'] = df_copy['OrderDate'].dt.to_period('Q')
        else:
            return "Error: Período de tiempo no válido. Use 'year', 'month' o 'quarter'."
        
        if metric == 'revenue':
            # Convertir LineTotal a numérico
            df_copy['LineTotal'] = pd.to_numeric(df_copy['LineTotal'], errors='coerce')
            trend_data = df_copy.groupby('TimeGroup')['LineTotal'].sum().reset_index()
            metric_name = "Ingresos"
            value_col = 'LineTotal'
        elif metric == 'volume':
            trend_data = df_copy.groupby('TimeGroup')['OrderQty'].sum().reset_index()
            metric_name = "Volumen de Ventas"
            value_col = 'OrderQty'
        elif metric == 'orders':
            trend_data = df_copy.groupby('TimeGroup').size().reset_index(name='OrderCount')
            metric_name = "Número de Pedidos"
            value_col = 'OrderCount'
        else:
            return "Error: Métrica no válida. Use 'revenue', 'volume' o 'orders'."
        
        # Calcular crecimiento porcentual
        trend_data['Growth'] = trend_data[value_col].pct_change() * 100
        
        result = f"Análisis de Tendencias de {metric_name} por {time_period}:\n\n"
        result += trend_data.to_markdown(index=False)
        
        # Resumen de tendencias
        if len(trend_data) > 1:
            avg_growth = trend_data['Growth'].dropna().mean()
            result += f"\n\n**Resumen de Tendencias:**\n"
            result += f"• Crecimiento promedio: {avg_growth:.1f}%\n"
            result += f"• Período con mayor {metric_name.lower()}: {trend_data.loc[trend_data[value_col].idxmax(), 'TimeGroup']}\n"
            result += f"• Período con menor {metric_name.lower()}: {trend_data.loc[trend_data[value_col].idxmin(), 'TimeGroup']}"
        
        return result
        
    except Exception as e:
        return f"Error al analizar las tendencias: {e}"


def analyze_geographic_performance(dataframe: pd.DataFrame, top_n: int = 10) -> str:
    """
    Analiza el rendimiento de ventas por país/región geográfica.
    
    Args:
        dataframe: El DataFrame principal de pandas.
        top_n: Número de países principales a mostrar.
    
    Returns:
        Una cadena de texto con el análisis geográfico.
    """
    if dataframe.empty:
        return "Error: El DataFrame de datos no está disponible."
    
    try:
        # Convertir LineTotal a numérico
        df_copy = dataframe.copy()
        df_copy['LineTotal'] = pd.to_numeric(df_copy['LineTotal'], errors='coerce')
        
        # Agrupar por país
        geo_analysis = df_copy.groupby('Country').agg({
            'OrderQty': 'sum',
            'LineTotal': 'sum',
            'ProductName': 'count'  # Contar productos como proxy del número de pedidos
        }).reset_index()
        
        # Renombrar columnas para mayor claridad
        geo_analysis.columns = ['País', 'Unidades Vendidas', 'Ingresos Totales', 'Número de Transacciones']
        
        # Ordenar por ingresos
        geo_analysis = geo_analysis.sort_values('Ingresos Totales', ascending=False)
        
        # Calcular porcentajes del total
        total_revenue = geo_analysis['Ingresos Totales'].sum()
        geo_analysis['Porcentaje del Total'] = (geo_analysis['Ingresos Totales'] / total_revenue * 100).round(2)
        
        result = f"Análisis de Rendimiento Geográfico (Top {top_n} países):\n\n"
        result += geo_analysis.head(top_n).to_markdown(index=False, floatfmt='.2f')
        
        # Estadísticas adicionales
        result += f"\n\n**Estadísticas Adicionales:**\n"
        result += f"• Total de ingresos globales: ${total_revenue:,.2f}\n"
        result += f"• País con mayor rendimiento: {geo_analysis.iloc[0]['País']} (${geo_analysis.iloc[0]['Ingresos Totales']:,.2f})\n"
        result += f"• Número total de países: {len(geo_analysis)}"
        
        return result
        
    except Exception as e:
        return f"Error al analizar el rendimiento geográfico: {e}"


def analyze_product_categories(dataframe: pd.DataFrame, analysis_type: str = 'performance') -> str:
    """
    Analiza las categorías de productos por rendimiento o características.
    
    Args:
        dataframe: El DataFrame principal de pandas.
        analysis_type: Tipo de análisis ('performance', 'diversity', 'trends').
    
    Returns:
        Una cadena de texto con el análisis de categorías.
    """
    if dataframe.empty:
        return "Error: El DataFrame de datos no está disponible."
    
    try:
        df_copy = dataframe.copy()
        df_copy['LineTotal'] = pd.to_numeric(df_copy['LineTotal'], errors='coerce')
        
        if analysis_type == 'performance':
            # Análisis de rendimiento por categoría
            cat_analysis = df_copy.groupby('ProductCategory').agg({
                'OrderQty': 'sum',
                'LineTotal': 'sum',
                'ProductName': 'nunique'  # Número de productos únicos
            }).reset_index()
            
            cat_analysis.columns = ['Categoría', 'Unidades Vendidas', 'Ingresos Totales', 'Productos Únicos']
            cat_analysis = cat_analysis.sort_values('Ingresos Totales', ascending=False)
            
            # Calcular métricas adicionales
            cat_analysis['Ingresos por Unidad'] = (cat_analysis['Ingresos Totales'] / cat_analysis['Unidades Vendidas']).round(2)
            
            result = f"Análisis de Rendimiento por Categoría de Producto:\n\n"
            result += cat_analysis.to_markdown(index=False, floatfmt='.2f')
            
        elif analysis_type == 'diversity':
            # Análisis de diversidad de productos por categoría
            diversity_analysis = df_copy.groupby('ProductCategory').agg({
                'ProductName': 'nunique',
                'Color': 'nunique',
                'Size': 'nunique'
            }).reset_index()
            
            diversity_analysis.columns = ['Categoría', 'Productos Únicos', 'Colores Únicos', 'Tamaños Únicos']
            diversity_analysis = diversity_analysis.sort_values('Productos Únicos', ascending=False)
            
            result = f"Análisis de Diversidad por Categoría de Producto:\n\n"
            result += diversity_analysis.to_markdown(index=False)
            
        elif analysis_type == 'trends':
            # Análisis de tendencias por categoría a lo largo del tiempo
            df_copy['OrderDate'] = pd.to_datetime(df_copy['OrderDate'])
            df_copy['Year'] = df_copy['OrderDate'].dt.year
            
            # Agrupar por categoría y año, sumar ingresos
            trend_analysis = df_copy.groupby(['ProductCategory', 'Year'])['LineTotal'].sum().reset_index()
            
            # Crear tabla pivotada de manera más robusta
            try:
                pivot_table = trend_analysis.pivot(index='ProductCategory', columns='Year', values='LineTotal').fillna(0)
                
                # Formatear los valores para mejor legibilidad
                pivot_table = pivot_table.round(2)
                
                result = f"Tendencias de Ingresos por Categoría y Año:\n\n"
                result += pivot_table.to_markdown(floatfmt='.2f')
                
            except Exception as pivot_error:
                # Fallback: mostrar datos en formato de tabla simple
                result = f"Tendencias de Ingresos por Categoría y Año:\n\n"
                result += trend_analysis.sort_values(['ProductCategory', 'Year']).to_markdown(index=False, floatfmt='.2f')
        
        else:
            return "Error: Tipo de análisis no válido. Use 'performance', 'diversity' o 'trends'."
        
        return result
        
    except Exception as e:
        return f"Error al analizar las categorías de productos: {e}"


def generate_sales_insights(dataframe: pd.DataFrame) -> str:
    """
    Genera insights automáticos sobre los datos de ventas.
    
    Args:
        dataframe: El DataFrame principal de pandas.
    
    Returns:
        Una cadena de texto con insights automáticos.
    """
    if dataframe.empty:
        return "Error: El DataFrame de datos no está disponible."
    
    try:
        df_copy = dataframe.copy()
        df_copy['LineTotal'] = pd.to_numeric(df_copy['LineTotal'], errors='coerce')
        df_copy['OrderDate'] = pd.to_datetime(df_copy['OrderDate'])
        
        insights = []
        
        # Insight 1: Producto más vendido
        top_product = df_copy.groupby('ProductName')['OrderQty'].sum().idxmax()
        top_product_qty = df_copy.groupby('ProductName')['OrderQty'].sum().max()
        insights.append(f"🚀 **Producto más vendido**: {top_product} con {top_product_qty:,} unidades")
        
        # Insight 2: Categoría más rentable
        top_category = df_copy.groupby('ProductCategory')['LineTotal'].sum().idxmax()
        top_category_revenue = df_copy.groupby('ProductCategory')['LineTotal'].sum().max()
        insights.append(f"💰 **Categoría más rentable**: {top_category} con ${top_category_revenue:,.2f}")
        
        # Insight 3: País con mayor volumen
        top_country = df_copy.groupby('Country')['OrderQty'].sum().idxmax()
        top_country_qty = df_copy.groupby('Country')['OrderQty'].sum().max()
        insights.append(f"🌍 **País con mayor volumen**: {top_country} con {top_country_qty:,} unidades")
        
        # Insight 4: Tendencia temporal
        df_copy['Year'] = df_copy['OrderDate'].dt.year
        yearly_revenue = df_copy.groupby('Year')['LineTotal'].sum()
        if len(yearly_revenue) > 1:
            growth_rate = ((yearly_revenue.iloc[-1] - yearly_revenue.iloc[0]) / yearly_revenue.iloc[0] * 100)
            trend = "creciente" if growth_rate > 0 else "decreciente"
            insights.append(f"📈 **Tendencia general**: {trend} con un cambio de {growth_rate:.1f}%")
        
        # Insight 5: Diversidad de productos
        unique_products = df_copy['ProductName'].nunique()
        unique_categories = df_copy['ProductCategory'].nunique()
        insights.append(f"🛍️ **Diversidad**: {unique_products:,} productos únicos en {unique_categories} categorías")
        
        # Insight 6: Rendimiento por tamaño
        if 'Size' in df_copy.columns:
            size_performance = df_copy.groupby('Size')['LineTotal'].sum().sort_values(ascending=False)
            best_size = size_performance.index[0]
            insights.append(f"📏 **Tamaño más popular**: {best_size}")
        
        result = "**🔍 Insights Automáticos de Ventas:**\n\n"
        for insight in insights:
            result += f"• {insight}\n"
        
        return result
        
    except Exception as e:
        return f"Error al generar insights: {e}"


def compare_periods(dataframe: pd.DataFrame, period1: str, period2: str, metric: str = 'revenue') -> str:
    """
    Compara el rendimiento entre dos períodos específicos.
    
    Args:
        dataframe: El DataFrame principal de pandas.
        period1: Primer período (formato: 'YYYY' o 'YYYY-MM').
        period2: Segundo período (formato: 'YYYY' o 'YYYY-MM').
        metric: Métrica a comparar ('revenue', 'volume', 'orders').
    
    Returns:
        Una cadena de texto con la comparación de períodos.
    """
    if dataframe.empty:
        return "Error: El DataFrame de datos no está disponible."
    
    try:
        df_copy = dataframe.copy()
        df_copy['OrderDate'] = pd.to_datetime(df_copy['OrderDate'])
        df_copy['LineTotal'] = pd.to_numeric(df_copy['LineTotal'], errors='coerce')
        
        # Determinar el formato del período
        if len(period1) == 4:  # Año
            df_copy['Period'] = df_copy['OrderDate'].dt.year.astype(str)
        else:  # Año-Mes
            df_copy['Period'] = df_copy['OrderDate'].dt.to_period('M').astype(str)
        
        # Filtrar solo los períodos de interés
        df_filtered = df_copy[df_copy['Period'].isin([period1, period2])]
        
        if df_filtered.empty:
            return f"No se encontraron datos para los períodos {period1} y {period2}."
        
        # Calcular métricas por período
        if metric == 'revenue':
            period_data = df_filtered.groupby('Period')['LineTotal'].sum()
            metric_name = "Ingresos"
        elif metric == 'volume':
            period_data = df_filtered.groupby('Period')['OrderQty'].sum()
            metric_name = "Volumen de Ventas"
        elif metric == 'orders':
            period_data = df_filtered.groupby('Period').size()
            metric_name = "Número de Pedidos"
        else:
            return "Error: Métrica no válida. Use 'revenue', 'volume' o 'orders'."
        
        # Calcular comparación
        value1 = period_data.get(period1, 0)
        value2 = period_data.get(period2, 0)
        
        if value1 == 0 or value2 == 0:
            return f"No hay datos suficientes para comparar los períodos {period1} y {period2}."
        
        change = value2 - value1
        change_pct = (change / value1) * 100
        
        result = f"**📊 Comparación de {metric_name} entre {period1} y {period2}:**\n\n"
        result += f"• **{period1}**: {value1:,.2f}\n"
        result += f"• **{period2}**: {value2:,.2f}\n"
        result += f"• **Cambio absoluto**: {change:+,.2f}\n"
        result += f"• **Cambio porcentual**: {change_pct:+.1f}%\n\n"
        
        # Interpretación
        if change > 0:
            result += f"✅ **Resultado**: {period2} tuvo un rendimiento **mejor** que {period1}."
        elif change < 0:
            result += f"❌ **Resultado**: {period2} tuvo un rendimiento **peor** que {period1}."
        else:
            result += f"➖ **Resultado**: Ambos períodos tuvieron el mismo rendimiento."
        
        return result
        
    except Exception as e:
        return f"Error al comparar períodos: {e}"