import requests
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
import seaborn as sns
from scipy import stats
import warnings
from tvDatafeed import TvDatafeed, Interval
import time

warnings.filterwarnings("ignore")


class CSEStockAnalyzer:
    def __init__(self):
        self.data = None
        self.symbol = None
        self.tv = TvDatafeed()
        self.live_price = None
        self.previous_close = None

    def fetch_cse_data(self, symbol, period="1y"):
        """Fetch real CSE stock data from TradingView"""
        self.symbol = symbol.upper()
        
        try:
            # TradingView uses 'CSELK' prefix for Colombo Stock Exchange
            # Symbols usually have .N0000 suffix for normal shares
            tv_symbol = f"{self.symbol}.N0000"
            
            print(f"Fetching real data for {tv_symbol} from TradingView (CSELK)...")
            # Calculate n_bars based on period
            n_bars = 252 # Default to 1 year of trading days
            if period == "1mo": n_bars = 22
            elif period == "3mo": n_bars = 66
            elif period == "6mo": n_bars = 126
            
            # Fetch data from TradingView
            df = self.tv.get_hist(
                symbol=tv_symbol,
                exchange='CSELK',
                interval=Interval.in_daily,
                n_bars=n_bars
            )
            
            if df is None or df.empty:
                print(f"No data found for {self.symbol} on TradingView. Using simulated data.")
                return self._fetch_simulated_data(symbol)
            
            # Reset index to get datetime
            df = df.reset_index()
            # Rename columns to match existing code logic
            # tvDatafeed columns: datetime, open, high, low, close, volume
            self.data = pd.DataFrame({
                "Date": df["datetime"],
                "Open": df["open"],
                "High": df["high"],
                "Low": df["low"],
                "Close": df["close"],
                "Volume": df["volume"],
            })
            
            # Set live price and previous close
            self.live_price = self.data['Close'].iloc[-1]
            if len(self.data) > 1:
                self.previous_close = self.data['Close'].iloc[-2]
            
            print(f"✓ Successfully fetched {len(self.data)} days of data for CSE: {self.symbol}")
            print(f"✓ Current Price: {self.live_price:.2f} LKR")
            
            if self.previous_close:
                change = self.live_price - self.previous_close
                change_pct = (change / self.previous_close) * 100
                arrow = "↑" if change > 0 else "↓" if change < 0 else "→"
                print(f"  {arrow} Change: {change:+.2f} ({change_pct:+.2f}%) from previous session")
                
            return True
            
        except Exception as e:
            print(f"Error fetching TradingView data: {e}")
            print("Falling back to simulated data...")
            return self._fetch_simulated_data(symbol)
    
    def get_lcharts_data(self):
        """Format OHLC data for Lightweight Charts"""
        if self.data is None or self.data.empty:
            return []
        
        lcharts_data = []
        for _, row in self.data.iterrows():
            # time can be timestamp or YYYY-MM-DD
            lcharts_data.append({
                "time": int(row["Date"].timestamp()) if hasattr(row["Date"], "timestamp") else str(row["Date"]).split()[0],
                "open": float(row["Open"]),
                "high": float(row["High"]),
                "low": float(row["Low"]),
                "close": float(row["Close"]),
            })
        return lcharts_data

    def get_volume_data(self):
        """Format Volume data for Lightweight Charts"""
        if self.data is None or self.data.empty:
            return []
        
        volume_data = []
        for i, row in self.data.iterrows():
            # Determine color based on price change
            color = "rgba(0, 150, 136, 0.45)" if row["Close"] >= row["Open"] else "rgba(255, 82, 82, 0.45)"
            volume_data.append({
                "time": int(row["Date"].timestamp()) if hasattr(row["Date"], "timestamp") else str(row["Date"]).split()[0],
                "value": float(row["Volume"]),
                "color": color
            })
        return volume_data

    def get_signal_markers(self, signals_df):
        """Format Buy/Sell signals for Lightweight Charts markers"""
        if signals_df is None or signals_df.empty:
            return []
            
        markers = []
        for i, row in signals_df.iterrows():
            if row["Signal"] == 1: # Buy
                markers.append({
                    "time": int(row["Date"].timestamp()) if hasattr(row["Date"], "timestamp") else str(row["Date"]).split()[0],
                    "position": "belowBar",
                    "color": "#2196F3", # Blue for Buy
                    "shape": "arrowUp",
                    "text": "BUY"
                })
            elif row["Signal"] == -1: # Sell
                markers.append({
                    "time": int(row["Date"].timestamp()) if hasattr(row["Date"], "timestamp") else str(row["Date"]).split()[0],
                    "position": "aboveBar",
                    "color": "#e91e63", # Pink/Red for Sell
                    "shape": "arrowDown",
                    "text": "SELL"
                })
        return markers
    
    def _fetch_simulated_data(self, symbol):
        """Fallback method to generate simulated data"""
        try:
            dates = pd.date_range(end=datetime.now(), periods=252, freq="D")
            
            # Generate realistic-looking stock data
            np.random.seed(hash(symbol) % 1000)
            base_price = np.random.uniform(50, 500)
            returns = np.random.normal(0.001, 0.02, 252)
            prices = [base_price]
            
            for ret in returns[1:]:
                prices.append(prices[-1] * (1 + ret))
            
            volumes = np.random.randint(10000, 500000, 252)
            
            self.data = pd.DataFrame(
                {
                    "Date": dates,
                    "Open": [p * np.random.uniform(0.98, 1.02) for p in prices],
                    "High": [p * np.random.uniform(1.00, 1.05) for p in prices],
                    "Low": [p * np.random.uniform(0.95, 1.00) for p in prices],
                    "Close": prices,
                    "Volume": volumes,
                }
            )
            
            print(f"⚠ Using simulated data for: {self.symbol}")
            return True
            
        except Exception as e:
            print(f"Error generating simulated data: {e}")
            return False

    def fetch_alternative_data(self, symbol):
        """Fetch data using TradingView (primary method)"""
        return self.fetch_cse_data(symbol)
    
    def get_live_price(self):
        """Get current live price from TradingView data"""
        if self.data is None or self.data.empty:
            return None
        
        # In a real app, we might poll TradingView more frequently
        # For now, we return the last Close price from the fetched data
        current_price = self.data['Close'].iloc[-1]
        prev_price = self.data['Close'].iloc[-2] if len(self.data) > 1 else current_price
        
        change = current_price - prev_price
        change_pct = (change / prev_price) * 100 if prev_price != 0 else 0
        
        return {
            'price': current_price,
            'change': change,
            'change_pct': change_pct,
            'previous': prev_price
        }

    def calculate_technical_indicators(self):
        """Calculate technical indicators"""
        if self.data is None:
            return None

        df = self.data.copy()

        # Moving Averages
        df["SMA_20"] = df["Close"].rolling(window=20).mean()
        df["SMA_50"] = df["Close"].rolling(window=50).mean()
        df["SMA_200"] = df["Close"].rolling(window=200).mean()

        # Exponential Moving Averages
        df["EMA_12"] = df["Close"].ewm(span=12).mean()
        df["EMA_26"] = df["Close"].ewm(span=26).mean()

        # MACD
        df["MACD"] = df["EMA_12"] - df["EMA_26"]
        df["Signal_Line"] = df["MACD"].ewm(span=9).mean()
        df["MACD_Histogram"] = df["MACD"] - df["Signal_Line"]

        # RSI
        delta = df["Close"].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        df["RSI"] = 100 - (100 / (1 + rs))

        # Bollinger Bands
        df["BB_Middle"] = df["Close"].rolling(window=20).mean()
        bb_std = df["Close"].rolling(window=20).std()
        df["BB_Upper"] = df["BB_Middle"] + (bb_std * 2)
        df["BB_Lower"] = df["BB_Middle"] - (bb_std * 2)

        # Volume indicators
        df["Volume_SMA"] = df["Volume"].rolling(window=20).mean()

        self.data = df
        return df

    def generate_signals(self):
        """Generate trading signals based on indicators"""
        if self.data is None:
            return None

        df = self.data.copy()

        # Initialize signals
        df["Signal"] = 0

        # RSI signals
        df.loc[df["RSI"] < 30, "Signal"] = 1  # Buy
        df.loc[df["RSI"] > 70, "Signal"] = -1  # Sell

        # MACD signals
        df.loc[
            (df["MACD"] > df["Signal_Line"])
            & (df["MACD"].shift(1) <= df["Signal_Line"].shift(1)),
            "Signal",
        ] = 1
        df.loc[
            (df["MACD"] < df["Signal_Line"])
            & (df["MACD"].shift(1) >= df["Signal_Line"].shift(1)),
            "Signal",
        ] = -1

        # Moving average crossover
        df.loc[
            (df["SMA_20"] > df["SMA_50"])
            & (df["SMA_20"].shift(1) <= df["SMA_50"].shift(1)),
            "Signal",
        ] = 1
        df.loc[
            (df["SMA_20"] < df["SMA_50"])
            & (df["SMA_20"].shift(1) >= df["SMA_50"].shift(1)),
            "Signal",
        ] = -1

        self.data = df
        return df

    def plot_price_chart(self):
        """Plot price chart with moving averages"""
        if self.data is None:
            return

        plt.figure(figsize=(15, 10))

        # Price and moving averages
        plt.subplot(2, 1, 1)
        plt.plot(
            self.data["Date"], self.data["Close"], label="Close Price", linewidth=2
        )
        plt.plot(self.data["Date"], self.data["SMA_20"], label="SMA 20", alpha=0.7)
        plt.plot(self.data["Date"], self.data["SMA_50"], label="SMA 50", alpha=0.7)
        plt.plot(self.data["Date"], self.data["SMA_200"], label="SMA 200", alpha=0.7)
        plt.fill_between(
            self.data["Date"],
            self.data["BB_Upper"],
            self.data["BB_Lower"],
            alpha=0.1,
            label="Bollinger Bands",
        )
        plt.title(f"CSE: {self.symbol} Price Chart")
        plt.legend()
        plt.grid(True, alpha=0.3)

        # Volume
        plt.subplot(2, 1, 2)
        plt.bar(self.data["Date"], self.data["Volume"], alpha=0.6, label="Volume")
        plt.plot(
            self.data["Date"],
            self.data["Volume_SMA"],
            label="Volume SMA",
            color="red",
            linewidth=2,
        )
        plt.title("Volume")
        plt.legend()
        plt.grid(True, alpha=0.3)

        plt.tight_layout()
        plt.show()

    def plot_indicators(self):
        """Plot technical indicators"""
        if self.data is None:
            return

        plt.figure(figsize=(15, 10))

        # RSI
        plt.subplot(3, 1, 1)
        plt.plot(self.data["Date"], self.data["RSI"], label="RSI", linewidth=2)
        plt.axhline(y=70, color="r", linestyle="--", alpha=0.7, label="Overbought")
        plt.axhline(y=30, color="g", linestyle="--", alpha=0.7, label="Oversold")
        plt.title("RSI Indicator")
        plt.legend()
        plt.grid(True, alpha=0.3)

        # MACD
        plt.subplot(3, 1, 2)
        plt.plot(self.data["Date"], self.data["MACD"], label="MACD", linewidth=2)
        plt.plot(
            self.data["Date"],
            self.data["Signal_Line"],
            label="Signal Line",
            linewidth=2,
        )
        plt.bar(
            self.data["Date"], self.data["MACD_Histogram"], alpha=0.6, label="Histogram"
        )
        plt.title("MACD")
        plt.legend()
        plt.grid(True, alpha=0.3)

        # Signals
        plt.subplot(3, 1, 3)
        plt.plot(self.data["Date"], self.data["Close"], label="Close Price", alpha=0.7)
        buy_signals = self.data[self.data["Signal"] == 1]
        sell_signals = self.data[self.data["Signal"] == -1]
        plt.scatter(
            buy_signals["Date"],
            buy_signals["Close"],
            color="green",
            marker="^",
            s=100,
            label="Buy Signal",
        )
        plt.scatter(
            sell_signals["Date"],
            sell_signals["Close"],
            color="red",
            marker="v",
            s=100,
            label="Sell Signal",
        )
        plt.title("Trading Signals")
        plt.legend()
        plt.grid(True, alpha=0.3)

        plt.tight_layout()
        plt.show()

    def get_stock_info(self):
        """Get comprehensive stock information"""
        if self.data is None:
            return None

        latest = self.data.iloc[-1]
        first = self.data.iloc[0]

        # Calculate returns
        total_return = ((latest["Close"] - first["Close"]) / first["Close"]) * 100

        # Basic stats
        info = {
            "Symbol": self.symbol,
            "Exchange": "CSE (Colombo Stock Exchange)",
            "Current Price": round(latest["Close"], 2),
            "Change": round(latest["Close"] - self.data.iloc[-2]["Close"], 2),
            "Change %": round(
                (
                    (latest["Close"] - self.data.iloc[-2]["Close"])
                    / self.data.iloc[-2]["Close"]
                )
                * 100,
                2,
            ),
            "Total Return %": round(total_return, 2),
            "Volume": int(latest["Volume"]),
            "Avg Volume": int(latest["Volume_SMA"]),
            "RSI": round(latest["RSI"], 2) if not pd.isna(latest["RSI"]) else "N/A",
            "SMA_20": round(latest["SMA_20"], 2)
            if not pd.isna(latest["SMA_20"])
            else "N/A",
            "SMA_50": round(latest["SMA_50"], 2)
            if not pd.isna(latest["SMA_50"])
            else "N/A",
            "SMA_200": round(latest["SMA_200"], 2)
            if not pd.isna(latest["SMA_200"])
            else "N/A",
        }

        return info

    def get_cse_stock_list(self):
        """Get list of major CSE stocks (simulated)"""
        # Common CSE stocks - replace with actual data
        cse_stocks = {
            "Commercial Bank": "COMB",
            "John Keells Holdings": "JKH",
            "Sri Lanka Telecom": "SLTL",
            "Ceylon Tobacco": "CTC",
            "Nestlé Lanka": "NEST",
            "Hayleys": "HAYL",
            "Aitken Spence": "SPEN",
            "Maskeliya Plantations": "MPL",
            "Browns Investments": "BIL",
            "Lanka IOC": "LIOC",
        }
        return cse_stocks

    def run_cse_analysis(self, symbol):
        """Run complete CSE analysis"""
        print(f"\n{'=' * 50}")
        print(f"CSE STOCK ANALYSIS FOR {symbol.upper()}")
        print(f"{'=' * 50}")

        # Fetch data
        if not self.fetch_alternative_data(symbol):
            return

        # Calculate indicators
        self.calculate_technical_indicators()

        # Generate signals
        self.generate_signals()

        # Display info
        info = self.get_stock_info()
        print(f"\nStock Information:")
        for key, value in info.items():
            print(f"  {key}: {value}")

        # Show available CSE stocks
        print(f"\nPopular CSE Stocks:")
        stocks = self.get_cse_stock_list()
        for name, code in stocks.items():
            print(f"  {code}: {name}")

        # Show charts
        self.plot_price_chart()
        self.plot_indicators()

        return self.data


# Installation and setup instructions
def print_setup_instructions():
    print("\n" + "=" * 60)
    print("COLOMBO STOCK EXCHANGE (CSE) ANALYZER SETUP")
    print("=" * 60)
    print("\nFor REAL CSE data, you need:")
    print("\n1. ALPHA VANTAGE API:")
    print("   - Sign up: https://www.alphavantage.co/support/#api-key")
    print("   - Free tier: 500 calls/day")
    print("   - Supports CSE with market=CSE parameter")

    print("\n2. CSE OFFICIAL DATA:")
    print("   - Contact CSE for API access")
    print("   - Paid subscription required")

    print("\n3. LOCAL PROVIDERS:")
    print("   - First Capital Holdings")
    print("   - NDB Securities")
    print("   - Asia Securities")

    print("\n4. INSTALLATION:")
    print("   pip install pandas numpy matplotlib seaborn requests")

    print("\n5. CONFIGURATION:")
    print("   - Add your API key to the code")
    print("   - Test with CSE symbols like: COMB, JKH, SLTL")
    print("=" * 60)


# Usage example
if __name__ == "__main__":
    print_setup_instructions()

    analyzer = CSEStockAnalyzer()

    # Show available stocks
    print("\nAvailable CSE stocks:")
    stocks = analyzer.get_cse_stock_list()
    for name, code in stocks.items():
        print(f"  {code}: {name}")

    symbol = input("\nEnter CSE stock symbol (e.g., COMB, JKH, SLTL): ").strip()

    if symbol:
        analyzer.run_cse_analysis(symbol)
