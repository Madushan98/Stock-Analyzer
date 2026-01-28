# 📈 CSE Stock Analyzer & Trading Dashboard

A premium, real-time trading dashboard for the **Colombo Stock Exchange (CSE)**. This application provides professional-grade technical analysis and interactive charting for Sri Lankan stocks, featuring live data integration from TradingView.

## 🚀 Features

- **Real-Time CSE Data**: Accurate prices for all major Colombo Stock Exchange listings (e.g., JKH, COMB, SLTL).
- **Binance-Style Dashboard**: Sleek dark-mode web interface built with Streamlit.
- **Interactive TradingView Charts**: High-performance candlestick charts using the Lightweight Charts library.
- **Automated Technical Indicators**:
  - RSI (Relative Strength Index)
  - MACD (Moving Average Convergence Divergence)
  - SMA (Simple Moving Averages: 20, 50, 200)
  - Bollinger Bands
- **Live Buy/Sell Signals**: Automated signal generation with visual markers on the live chart.
- **Auto-Refresh**: Periodic market updates without manual page reloading.

## 🛠️ Installation

1. **Clone the repository** (or download the files).
2. **Create a virtual environment**:
   ```bash
   python -m venv venv
   ```
3. **Activate the virtual environment**:
   - Windows: `.\venv\Scripts\activate`
   - Mac/Linux: `source venv/bin/activate`
4. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   pip install streamlit streamlit-lightweight-charts tradingview-datafeed
   ```

## 🖥️ Usage

To launch the web dashboard:

```bash
streamlit run app.py
```

Access the dashboard in your browser at `http://localhost:8501`.

## ⚙️ Configuration

- **Symbols**: Enter CSE symbols (e.g., `JKH`, `COMB`). The application automatically maps them to TradingView's `CSELK` exchange format.
- **Intervals**: Adjust the data refresh rate and historical lookback period via the sidebar.

## 🛡️ Security

This application uses public TradingView data feeds. No private API keys or personal credentials are required for basic usage.

## 📜 License
MIT License
