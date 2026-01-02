import streamlit as st

import yfinance as yf

import pandas as pd

import seaborn as sns

import matplotlib.pyplot as plt

import datetime as dt

import numpy as np

# Configuración de la página

st.set_page_config(page_title="QuantCorr Dashboard", layout="wide")

# Estilo personalizado

st.markdown("""

    <style>

    .main { background-color: #f8fafc; }

    .stButton>button { width: 100%; border-radius: 10px; height: 3em; background-color: #2563eb; color: white; font-weight: bold; }

    .stTextInput>div>div>input { border-radius: 10px; }

    </style>

    """, unsafe_allow_html=True)

st.title("📊 Analizador de Correlación de Activos")

st.caption("Herramienta de análisis cuantitativo para diversificación de portafolios")

# Sidebar: Configuración

with st.sidebar:

    st.header("⚙️ Configuración")



    tickers_input = st.text_area(

        "Ingresa los Tickers (Yahoo Finance)",

        "AAPL, MSFT, AMZN, GOOGL, TSLA",

        help="Símbolos separados por comas. Ej: AAPL, BTC-USD, GC=F"

    )



    col1, col2 = st.columns(2)

    with col1:

        start_date = st.date_input("Fecha Inicio", dt.date(2015, 1, 1))

    with col2:

        end_date = st.date_input("Fecha Fin", dt.date.today())



    freq = st.selectbox(

        "Frecuencia de Datos",

        options=["Diario", "Semanal", "Mensual"],

        index=0

    )



    interval = "1d" if freq == "Diario" else "1wk" if freq == "Semanal" else "1mo"



    calculate = st.button("Calcular Correlación")

# Lógica de cálculo

if calculate:

    tickers = [t.strip().upper() for t in tickers_input.split(",")]



    try:

        with st.spinner('Descargando datos de Yahoo Finance...'):

            data = yf.download(tickers, start=start_date, end=end_date, interval=interval, auto_adjust=True)



        if data.empty:

            st.error("No se encontraron datos para los tickers o el rango de fechas proporcionado.")

        else:

            # Extraer solo los precios de cierre

            # Si hay más de un ticker, yfinance devuelve un MultiIndex

            prices = data['Close']



            # Calcular retornos logarítmicos

            # ln(P_t / P_t-1)

            returns = np.log(prices / prices.shift(1)).dropna()



            # Matriz de Correlación

            corr_matrix = returns.corr()



            # --- Visualización ---

            col_main1, col_main2 = st.columns([2, 1])



            with col_main1:

                st.subheader("🔥 Mapa de Calor de Correlación")

                fig, ax = plt.subplots(figsize=(10, 8))

                sns.heatmap(

                    corr_matrix,

                    annot=True,

                    cmap="RdYlBu",

                    center=0,

                    fmt=".2f",

                    linewidths=.5,

                    square=True,

                    cbar_kws={"shrink": .8}

                )

                plt.title(f"Matriz de Correlación ({freq})")

                st.pyplot(fig)



            with col_main2:

                st.subheader("🔢 Matriz de Datos")

                st.dataframe(corr_matrix.style.background_gradient(cmap='RdYlBu', axis=None).format("{:.3f}"))



                with st.expander("Interpretación"):

                    st.write("""

                    - **1.0**: Correlación positiva perfecta.

                    - **0.0**: Los activos no tienen relación. Ideal para diversificar.

                    - **-1.0**: Correlación negativa. Uno sube cuando el otro baja.

                    """)



            # --- Análisis de Activos ---

            #st.divider()

            #st.subheader("📈 Rendimiento de los Activos (Normalizado)")

            # Normalizar a base 1 para comparar

            #normalized_prices = (prices / prices.iloc[0] * 1)

            #st.line_chart(normalized_prices)



    except Exception as e:

        st.error(f"Ocurrió un error inesperado: {str(e)}")

else:

    st.info("Ajusta los parámetros en la barra lateral y haz clic en 'Calcular Correlación' para comenzar.")

# Footer informativo

