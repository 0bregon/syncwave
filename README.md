# syncwave
Repositorio del grupo syncwave

# 💻 MarketTech AI
<p align="center">
  <a href="https://markettechai.streamlit.app">
    <img src="https://img.shields.io/badge/🚀_Abrir_MarketTech_AI-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Abrir app">
  </a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white">
  <img src="https://img.shields.io/badge/Pandas-150458?style=flat&logo=pandas&logoColor=white">
  <img src="https://img.shields.io/badge/Streamlit-FF4B4B?style=flat&logo=streamlit&logoColor=white">
  <img src="https://img.shields.io/badge/Plotly-3F4F75?style=flat&logo=plotly&logoColor=white">
  <img src="https://img.shields.io/badge/Gemini-8E75B2?style=flat&logo=googlegemini&logoColor=white">
</p>

MarketTech AI es un proyecto académico desarrollado con Python que busca recopilar, organizar y analizar los precios de componentes de computadoras.

El proyecto surge ante la dificultad de encontrar información centralizada que permita comparar precios entre comercios y conocer cómo evolucionan los costos de los componentes tecnológicos a lo largo del tiempo.

Mediante herramientas de procesamiento de datos e inteligencia artificial, se busca facilitar el acceso a información organizada y contribuir a que los consumidores tomen decisiones de compra más informadas.

Actualmente la aplicación analiza el **mercado de Estados Unidos**: precios de GPU, CPU y RAM (Pricify) e indicadores económicos (Banco Mundial).

## Secciones de la aplicación

| Sección | Contenido |
|---|---|
| Inicio | Resumen de productos, precio mediano por categoría y tendencia |
| Datos del mercado | Tabla con filtros, buscador, calidad de datos y actualización desde las fuentes |
| Análisis de precios | Estadísticas, extremos de precio, variaciones semanales y tendencias |
| Indicadores económicos | Inflación y crecimiento del PIB de EE. UU. |
| Interpretación con IA | Informe generado por Google Gemini a partir de los resultados |

## Tecnologías

- **Python** y **Pandas**: obtención, limpieza y análisis de datos.
- **Streamlit**: interfaz web.
- **Plotly**: gráficas interactivas.
- **Google Gemini**: interpretación de resultados.

## Estructura

```
syncwave/
├── main.py                  # Punto de entrada y menú de navegación
├── pages/                   # Una página por sección
│   ├── inicio.py
│   ├── datos_mercado.py
│   ├── analisis_precios.py
│   ├── indicadores_economicos.py
│   └── interpretacion_ia.py
├── utils/                   # Lógica (sin interfaz)
│   ├── datos.py             # Descarga, limpieza y carga de datos
│   ├── analisis.py          # Estadísticas con Pandas
│   └── ia.py                # Conexión con Gemini
├── datos/                   # CSV limpios
├── MarketTech_AI.ipynb      # Notebook con el análisis completo
└── requirements.txt
```

## Cómo ejecutarlo

```bash
pip install -r requirements.txt
streamlit run main.py
```

La aplicación se abre en `http://localhost:8501`.

Para usar la interpretación con IA, crea un archivo `.env` en la carpeta del proyecto (puedes copiar `.env.example`) con tu clave de Gemini:

```
GEMINI_API_KEY=tu_clave
```

El archivo `.env` no se sube a GitHub.

## Valor UNESCO

**Libertad de expresión y ética tecnológica:** acceso a información confiable, transparencia de las fuentes y uso responsable de la inteligencia artificial.

## Limitaciones

- Los precios provienen de una muestra de productos comerciales.
- Los índices de hardware son diarios y los indicadores económicos son anuales: se analizan por separado y no se establece causalidad entre ellos.

## Fuentes

- Pricify — PC Hardware Prices: https://github.com/pricify-ai/pc-hardware-prices (CC BY 4.0)
- Banco Mundial — World Bank Open Data: https://data.worldbank.org/
- Google Gemini API: https://ai.google.dev/gemini-api/docs
