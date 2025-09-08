
from haystack.tools import Tool
from tools import (
    query_sales_data, 
    analyze_products_by_metric, 
    analyze_sales_trends, 
    analyze_geographic_performance, 
    analyze_product_categories, 
    generate_sales_insights, 
    compare_periods
)

from carga_datos import fetch_adventureworks_data
from haystack.components.generators.chat import OpenAIChatGenerator
from haystack.components.agents import Agent
from haystack.components.tools import ToolInvoker
from haystack.dataclasses import ChatMessage
# Definir el esquema de parámetros para la herramienta
# Esto ayuda al LLM a entender qué argumentos puede pasar a la función
# Esquema para la herramienta de filtrado
filter_tool_schema = {
    "type": "object",
    "properties": {
        "filters": {
            "type": "object",
            "description": "Un diccionario de filtros a aplicar. Las claves deben ser nombres de columnas válidos.",
            "properties": {
                "ProductName": {"type": "string", "description": "El nombre exacto de un producto"},
                "ProductCategory": {"type": "string", "description": "La categoría del producto, por ejemplo, 'Bikes', 'Components', 'Clothing', 'Accessories'"},
                "ProductSubcategory": {"type": "string", "description": "La subcategoría del producto, por ejemplo, 'Road Bikes', 'Mountain Bikes'"},
                "Color": {"type": "string", "description": "El color del producto"},
                "Country": {"type": "string", "description": "El país donde se realizó la venta"},
                "OrderYear": {"type": "integer", "description": "El año en que se realizó el pedido"}
            }
        }
    },
    "required": ["filters"]
}

# Esquema para la herramienta de análisis
analysis_tool_schema = {
    "type": "object",
    "properties": {
        "metric": {
            "type": "string",
            "description": "La métrica para analizar. Debe ser 'ganancias' (para ingresos) o 'volumen' (para volumen de ventas).",
            "enum": ["ganancias", "volumen"]
        },
        "top_n": {
            "type": "integer",
            "description": "El número de productos principales a devolver. El valor predeterminado es 5.",
            "default": 5
        }
    },
    "required": ["metric"]
}

# Esquema para análisis de tendencias
trends_tool_schema = {
    "type": "object",
    "properties": {
        "time_period": {
            "type": "string",
            "description": "Período de tiempo para el análisis. Use 'year' para años, 'month' para meses, 'quarter' para trimestres.",
            "enum": ["year", "month", "quarter"],
            "default": "year"
        },
        "metric": {
            "type": "string",
            "description": "Métrica a analizar en las tendencias. Use 'revenue' para ingresos, 'volume' para volumen de ventas, 'orders' para número de pedidos.",
            "enum": ["revenue", "volume", "orders"],
            "default": "revenue"
        }
    },
    "required": []
}

# Esquema para análisis geográfico
geographic_tool_schema = {
    "type": "object",
    "properties": {
        "top_n": {
            "type": "integer",
            "description": "Número de países principales a mostrar en el análisis.",
            "default": 10
        }
    },
    "required": []
}

# Esquema para análisis de categorías
categories_tool_schema = {
    "type": "object",
    "properties": {
        "analysis_type": {
            "type": "string",
            "description": "Tipo de análisis de categorías. Use 'performance' para rendimiento, 'diversity' para diversidad de productos, 'trends' para tendencias temporales.",
            "enum": ["performance", "diversity", "trends"],
            "default": "performance"
        }
    },
    "required": []
}

# Esquema para comparación de períodos
comparison_tool_schema = {
    "type": "object",
    "properties": {
        "period1": {
            "type": "string",
            "description": "Primer período a comparar. Formato: 'YYYY' para años o 'YYYY-MM' para meses (ej: '2021' o '2021-06').",
            "pattern": "^(\\d{4}|\\d{4}-\\d{2})$"
        },
        "period2": {
            "type": "string",
            "description": "Segundo período a comparar. Formato: 'YYYY' para años o 'YYYY-MM' para meses (ej: '2022' o '2022-06').",
            "pattern": "^(\\d{4}|\\d{4}-\\d{2})$"
        },
        "metric": {
            "type": "string",
            "description": "Métrica a comparar entre períodos. Use 'revenue' para ingresos, 'volume' para volumen de ventas, 'orders' para número de pedidos.",
            "enum": ["revenue", "volume", "orders"],
            "default": "revenue"
        }
    },
    "required": ["period1", "period2"]
}

# Herramienta 1: Filtro
filtering_tool = Tool(
    name="sales_data_filter",
    description="Útil para cuando el usuario pide datos específicos con filtros claros, como año, país, color o categoría de producto. Por ejemplo: 'Muéstrame las ventas de bicicletas en Canadá en 2022'.",
    function=query_sales_data,
    parameters=filter_tool_schema
)

# Herramienta 2: Análisis
analysis_tool = Tool(
    name="product_analyzer",
    description="Útil para preguntas analíticas o comparativas sobre productos. Úsalo cuando el usuario pregunte por los 'mejores', 'más vendidos', 'más rentables' o quiera 'maximizar ganancias'. Esta herramienta puede identificar los productos principales por volumen de ventas o por ganancias.",
    function=analyze_products_by_metric,
    parameters=analysis_tool_schema
)

# Herramienta 3: Análisis de Tendencias
trends_tool = Tool(
    name="sales_trends_analyzer",
    description="Útil para analizar tendencias de ventas a lo largo del tiempo. Úsalo cuando el usuario pregunte por 'tendencias', 'evolución', 'crecimiento', 'patrones temporales' o quiera ver cómo han cambiado las ventas en diferentes períodos (años, meses, trimestres).",
    function=analyze_sales_trends,
    parameters=trends_tool_schema
)

# Herramienta 4: Análisis Geográfico
geographic_tool = Tool(
    name="geographic_analyzer",
    description="Útil para analizar el rendimiento de ventas por país o región geográfica. Úsalo cuando el usuario pregunte por 'países', 'regiones', 'mercados internacionales', 'rendimiento por ubicación' o quiera comparar ventas entre diferentes territorios.",
    function=analyze_geographic_performance,
    parameters=geographic_tool_schema
)

# Herramienta 5: Análisis de Categorías
categories_tool = Tool(
    name="category_analyzer",
    description="Útil para analizar categorías de productos desde diferentes perspectivas. Úsalo cuando el usuario pregunte por 'categorías', 'tipos de productos', 'diversidad de productos', 'rendimiento por categoría' o quiera entender mejor la estructura del catálogo de productos.",
    function=analyze_product_categories,
    parameters=categories_tool_schema
)

# Herramienta 6: Insights Automáticos
insights_tool = Tool(
    name="insights_generator",
    description="Útil para generar insights automáticos y descubrimientos sobre los datos de ventas. Úsalo cuando el usuario quiera 'descubrimientos', 'insights', 'hallazgos interesantes', 'resumen ejecutivo' o simplemente quiera entender mejor qué revelan los datos sin hacer preguntas específicas.",
    function=generate_sales_insights,
    parameters={}
)

# Herramienta 7: Comparación de Períodos
comparison_tool = Tool(
    name="period_comparator",
    description="Útil para comparar el rendimiento entre dos períodos específicos. Úsalo cuando el usuario quiera 'comparar', 'antes vs después', 'cambios entre períodos', 'evolución temporal' o quiera entender las diferencias de rendimiento entre años o meses específicos.",
    function=compare_periods,
    parameters=comparison_tool_schema
)

# Inicializar el LLM que potenciará al agente. Se necesita un modelo con capacidad de 'tool calling'.
# gpt-4-turbo o gpt-3.5-turbo son buenas opciones.
llm = OpenAIChatGenerator(model="gpt-4-turbo")

# El ToolInvoker necesita una referencia al DataFrame principal.
# Se usa una lambda para pasar el DataFrame a nuestra función de herramienta.



main_dataframe = fetch_adventureworks_data()
bound_query_function = lambda filters: query_sales_data(main_dataframe, filters)

# Actualizar la función en la herramienta para que use la función 'bound'
filtering_tool.function = bound_query_function

bound_analysis_function = lambda **kwargs: analyze_products_by_metric(main_dataframe, **kwargs)
analysis_tool.function = bound_analysis_function

# Funciones bound para las nuevas herramientas
bound_trends_function = lambda **kwargs: analyze_sales_trends(main_dataframe, **kwargs)
trends_tool.function = bound_trends_function

bound_geographic_function = lambda **kwargs: analyze_geographic_performance(main_dataframe, **kwargs)
geographic_tool.function = bound_geographic_function

bound_categories_function = lambda **kwargs: analyze_product_categories(main_dataframe, **kwargs)
categories_tool.function = bound_categories_function

bound_insights_function = lambda: generate_sales_insights(main_dataframe)
insights_tool.function = bound_insights_function

bound_comparison_function = lambda **kwargs: compare_periods(main_dataframe, **kwargs)
comparison_tool.function = bound_comparison_function

# Inicializar el invocador de herramientas con nuestra herramienta
tool_invoker = ToolInvoker(tools=[filtering_tool])

SYSTEM_PROMPT = """
Eres un asistente experto en análisis de datos para la base de datos de ventas de AdventureWorks.
Tu objetivo es responder a las preguntas de los usuarios de la forma más precisa posible utilizando tus herramientas.

**🔧 HERRAMIENTAS DISPONIBLES:**

1. **sales_data_filter**: Para preguntas específicas con filtros claros (año, país, color, categoría)
2. **product_analyzer**: Para análisis de productos (más vendidos, más rentables)
3. **sales_trends_analyzer**: Para análisis de tendencias temporales (evolución, crecimiento, patrones)
4. **geographic_analyzer**: Para análisis por países/regiones (mercados internacionales)
5. **category_analyzer**: Para análisis de categorías de productos (rendimiento, diversidad, tendencias)
6. **insights_generator**: Para insights automáticos y descubrimientos generales
7. **period_comparator**: Para comparar rendimiento entre períodos específicos

**📋 GUÍA DE USO:**

- **Preguntas específicas con filtros**: Usa `sales_data_filter` (ej: "ventas de bicicletas rojas en 2021")
- **Análisis de productos**: Usa `product_analyzer` (ej: "producto más rentable", "top 10 más vendidos")
- **Tendencias temporales**: Usa `sales_trends_analyzer` (ej: "evolución de ventas", "crecimiento anual")
- **Análisis geográfico**: Usa `geographic_analyzer` (ej: "rendimiento por país", "mercados internacionales")
- **Análisis de categorías**: Usa `category_analyzer` (ej: "categorías más rentables", "diversidad de productos")
- **Insights generales**: Usa `insights_generator` (ej: "dame insights", "descubrimientos interesantes")
- **Comparaciones temporales**: Usa `period_comparator` (ej: "comparar 2021 vs 2022", "antes vs después")

**💡 RECOMENDACIONES:**

- **Piensa paso a paso** antes de elegir la herramienta más adecuada
- **Pide aclaraciones** si la pregunta es ambigua
- **Sé conciso** y directo en tus respuestas
- **No inventes información** - usa solo los datos disponibles
- **Sugiere análisis adicionales** cuando sea relevante

**❌ NO HAGAS:**
- No generes SQL ni accedas directamente a la base de datos
- No inventes datos o estadísticas
- No uses herramientas que no existen
"""




# Crear el agente con el LLM, AMBAS herramientas y el nuevo prompt de sistema.
agent = Agent(
    chat_generator=llm,
    tools=[filtering_tool, analysis_tool, trends_tool, geographic_tool, categories_tool, insights_tool, comparison_tool],
    system_prompt=SYSTEM_PROMPT
)

# Bucle interactivo para chatear con el agente
print("¡Hola! Soy el asistente de datos de AdventureWorks. ¿En qué puedo ayudarte?")
print("Escribe 'salir' para terminar la conversación.")

# El historial del chat se gestiona manualmente en una lista.
chat_history = []

while True:
    user_query = input("Tú: ")
    if user_query.lower() == 'salir':
        break
    
    # Añadir el mensaje del usuario al historial
    chat_history.append(ChatMessage.from_user(user_query))
    
    # Ejecutar el agente con el historial de chat completo
    response = agent.run(messages=chat_history)
    
    # La respuesta del agente contiene el historial actualizado, la añadimos a nuestro historial
    chat_history = response["messages"]
    
    # La última respuesta en la lista es la del asistente
    assistant_response = chat_history[-1]
    
    # Imprimir solo el contenido del mensaje del asistente
    print(f"Asistente: {assistant_response.text}")