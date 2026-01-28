import streamlit as st
import pandas as pd
import numpy as np
import time
from datetime import datetime
from cse_stock_analyzer import CSEStockAnalyzer
from streamlit_lightweight_charts import renderLightweightCharts

# Page Configuration
st.set_page_config(
    page_title="CSE Trading Dashboard",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Binance-style look
st.markdown("""
<style>
    .main {
        background-color: #0b0e11;
        color: #eaecef;
    }
    .stMetric {
        background-color: #1e2329;
        padding: 15px;
        border-radius: 10px;
        border: 1px solid #2b3139;
    }
</style>
""", unsafe_allow_html=True)

# Initialize Analyzer in Session State
if 'analyzer' not in st.session_state:
    st.session_state.analyzer = CSEStockAnalyzer()

analyzer = st.session_state.analyzer

# Sidebar
st.sidebar.title("💎 CSE Premium")
symbol = st.sidebar.text_input("Enter Stock Symbol", value="JKH").upper()
period = st.sidebar.selectbox("Period", ["1mo", "3mo", "6mo", "1y"], index=3)
refresh_rate = st.sidebar.slider("Refresh Interval (s)", 5, 60, 10)

st.sidebar.markdown("---")
st.sidebar.subheader("Technical Overlays")
show_sma = st.sidebar.checkbox("Simple Moving Averages", value=True)
show_bb = st.sidebar.checkbox("Bollinger Bands", value=True)
show_vol = st.sidebar.checkbox("Volume", value=True)

# Top Metrics Row
col1, col2, col3, col4 = st.columns(4)

def load_data(symbol, period):
    success = analyzer.fetch_cse_data(symbol, period)
    if success:
        data = analyzer.data
        indicators = analyzer.calculate_technical_indicators()
        signals = analyzer.generate_signals()
        return data, indicators, signals
    return None, None, None

data, indicators, signals = load_data(symbol, period)

if data is not None:
    live = analyzer.get_live_price()
    
    with col1:
        st.metric("Price", f"{live['price']:.2f} LKR", f"{live['change_pct']:.2f}%")
    with col2:
        st.metric("Volume", f"{data['Volume'].iloc[-1]:,.0f}")
    with col3:
        rsi = indicators['RSI'].iloc[-1]
        st.metric("RSI", f"{rsi:.2f}", "Overbought" if rsi > 70 else "Oversold" if rsi < 30 else "Neutral")
    with col4:
        signal = signals['Signal'].iloc[-1]
        signal_text = "BUY" if signal == 1 else "SELL" if signal == -1 else "HOLD"
        color = "green" if signal == 1 else "red" if signal == -1 else "white"
        st.write(f"### Latest Signal: :{color}[{signal_text}]")

    # Main Chart Layout
    chart_multipane = [
        {
            "chart": {
                "height": 500,
                "layout": {
                    "background": {"type": "solid", "color": "#16181e"},
                    "textColor": "#d1d4dc",
                },
                "grid": {
                    "vertLines": {"color": "#2b2b43"},
                    "horzLines": {"color": "#2b2b43"},
                },
            },
            "series": [
                {
                    "type": "Candlestick",
                    "data": analyzer.get_lcharts_data(),
                    "options": {
                        "upColor": "#26a69a",
                        "downColor": "#ef5350",
                        "borderVisible": False,
                        "wickUpColor": "#26a69a",
                        "wickDownColor": "#ef5350",
                    },
                    "markers": analyzer.get_signal_markers(signals)
                }
            ]
        }
    ]

    # Add SMA Overlays
    if show_sma:
        sma20_data = [{"time": int(row["Date"].timestamp()) if hasattr(row["Date"], "timestamp") else str(row["Date"]).split()[0], "value": float(row["SMA_20"])} for _, row in indicators.dropna(subset=['SMA_20']).iterrows()]
        chart_multipane[0]["series"].append({
            "type": "Line",
            "data": sma20_data,
            "options": {"color": "#2962FF", "lineWidth": 1, "title": "SMA 20"}
        })

    # Add Volume
    if show_vol:
        chart_multipane.append({
            "chart": {
                "height": 150,
                "layout": {
                    "background": {"type": "solid", "color": "#16181e"},
                    "textColor": "#d1d4dc",
                },
            },
            "series": [
                {
                    "type": "Histogram",
                    "data": analyzer.get_volume_data(),
                    "options": {"title": "Volume"}
                }
            ]
        })

    st.subheader(f"📊 {symbol} Market View")
    renderLightweightCharts(chart_multipane, "main_chart")

    # Signals History Table
    with st.expander("Show Signals History"):
        st.dataframe(signals[signals['Signal'] != 0].sort_values('Date', ascending=False), use_container_width=True)

    # Auto-Refresh
    time.sleep(refresh_rate)
    st.rerun()

else:
    st.error(f"Failed to load data for {symbol}. Please check the symbol and try again.")
    if st.button("Retry"):
        st.rerun()
