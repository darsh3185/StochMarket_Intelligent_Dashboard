import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
import time
from datetime import datetime

st.set_page_config(page_title="Stock Intelligence Dashboard", layout="wide")

# ================= HEADER =================
st.markdown("<h1 style='text-align:center;'>📊 Stock Market Intelligence Dashboard</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center;'>Real-Time Financial Analytics & Technical Indicators</p>", unsafe_allow_html=True)
st.markdown("---")

# ================= SIDEBAR =================
st.sidebar.header("⚙️ Dashboard Controls")

symbols_input = st.sidebar.text_input(
    "Enter Stock Symbols (comma separated)",
    "AAPL,TSLA"
)

refresh = st.sidebar.checkbox("Enable Auto Refresh (10 sec)")

symbols = [s.strip().upper() for s in symbols_input.split(",")]

# ================= MAIN =================
if symbols:

    col1, col2, col3 = st.columns(3)

    for idx, symbol in enumerate(symbols[:3]):

        data = yf.download(symbol, period="1d", interval="5m", progress=False)

        if not data.empty:
            latest_price = float(data["Close"].dropna().iloc[-1])
            prev_close = float(data["Close"].dropna().iloc[-2])
            change = latest_price - prev_close
            percent_change = (change / prev_close) * 100

            if idx == 0:
                col1.metric(symbol, f"${latest_price:.2f}", f"{percent_change:.2f}%")
            elif idx == 1:
                col2.metric(symbol, f"${latest_price:.2f}", f"{percent_change:.2f}%")
            elif idx == 2:
                col3.metric(symbol, f"${latest_price:.2f}", f"{percent_change:.2f}%")

    st.markdown("---")

    # ================= DETAILED ANALYSIS =================
    for symbol in symbols:

        try:
            data = yf.download(symbol, period="7d", interval="5m", progress=False)

            if not data.empty:

                if isinstance(data.columns, pd.MultiIndex):
                    data.columns = data.columns.get_level_values(0)

                st.subheader(f"📈 Detailed Analysis - {symbol}")

                # Moving Averages
                data["SMA_20"] = data["Close"].rolling(window=20).mean()
                data["SMA_50"] = data["Close"].rolling(window=50).mean()

                # RSI
                delta = data["Close"].diff()
                gain = delta.clip(lower=0)
                loss = -delta.clip(upper=0)
                avg_gain = gain.rolling(window=14).mean()
                avg_loss = loss.rolling(window=14).mean()
                rs = avg_gain / avg_loss
                data["RSI"] = 100 - (100 / (1 + rs))

                # Price Chart
                fig_price = go.Figure()

                fig_price.add_trace(go.Candlestick(
                    x=data.index,
                    open=data['Open'],
                    high=data['High'],
                    low=data['Low'],
                    close=data['Close'],
                    name="Price"
                ))

                fig_price.add_trace(go.Scatter(
                    x=data.index,
                    y=data["SMA_20"],
                    mode="lines",
                    name="SMA 20"
                ))

                fig_price.add_trace(go.Scatter(
                    x=data.index,
                    y=data["SMA_50"],
                    mode="lines",
                    name="SMA 50"
                ))

                fig_price.update_layout(
                    template="plotly_dark",
                    xaxis_rangeslider_visible=False,
                    height=500
                )

                st.plotly_chart(fig_price, use_container_width=True)

                # Volume
                fig_volume = go.Figure()
                fig_volume.add_trace(go.Bar(
                    x=data.index,
                    y=data["Volume"],
                    name="Volume"
                ))
                fig_volume.update_layout(template="plotly_dark", height=300)
                st.plotly_chart(fig_volume, use_container_width=True)

                # RSI
                fig_rsi = go.Figure()
                fig_rsi.add_trace(go.Scatter(
                    x=data.index,
                    y=data["RSI"],
                    mode="lines",
                    name="RSI"
                ))
                fig_rsi.add_hline(y=70)
                fig_rsi.add_hline(y=30)
                fig_rsi.update_layout(template="plotly_dark", height=300)
                st.plotly_chart(fig_rsi, use_container_width=True)

                st.markdown("---")

        except Exception as e:
            st.error(f"Error fetching {symbol}: {e}")

    # ================= COMPARISON =================
    st.subheader("📊 Multi-Stock Closing Price Comparison")

    comparison_fig = go.Figure()

    for symbol in symbols:
        data = yf.download(symbol, period="7d", interval="1d", progress=False)
        if not data.empty:
            comparison_fig.add_trace(go.Scatter(
                x=data.index,
                y=data["Close"],
                mode="lines",
                name=symbol
            ))

    comparison_fig.update_layout(template="plotly_dark", height=500)
    st.plotly_chart(comparison_fig, use_container_width=True)

# ================= FOOTER =================
st.markdown("---")
st.markdown(
    f"<p style='text-align:center;'>Last Updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>",
    unsafe_allow_html=True
)

# ================= AUTO REFRESH =================
if refresh:
    time.sleep(10)
    st.rerun()