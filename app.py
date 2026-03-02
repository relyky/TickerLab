import streamlit as st
import yfinance as yf
import plotly.express as px

st.title("TickerLab")

col1, col2 = st.columns([4, 1])
with col1:
    symbol_input = st.text_input("Ticker", placeholder="e.g. AAPL, 2330.TW", label_visibility="collapsed")
with col2:
    submit = st.button("Submit", use_container_width=True)

if submit and symbol_input:
    st.session_state["symbol"] = symbol_input.strip().upper()
    st.session_state["data"] = None  # 清除舊快取

if "symbol" in st.session_state and st.session_state["symbol"]:
    symbol = st.session_state["symbol"]

    if st.session_state.get("data") is None:
        with st.spinner(f"Fetching data for {symbol}..."):
            try:
                ticker = yf.Ticker(symbol)
                info = ticker.info
                hist = ticker.history(period="35d")
                hist = hist.tail(30)

                if hist.empty:
                    st.error(f"找不到股票代碼「{symbol}」，請確認後重試。")
                    st.stop()

                st.session_state["data"] = {
                    "info": info,
                    "hist": hist,
                }
            except Exception as e:
                st.error(f"查詢失敗：{e}")
                st.stop()

    data = st.session_state.get("data")
    if data:
        info = data["info"]
        hist = data["hist"]

        st.divider()

        # Company Info
        st.subheader("Company Info")
        c1, c2, c3 = st.columns(3)
        c1.metric("公司名稱", info.get("longName") or info.get("shortName") or symbol)
        c2.metric("產業", info.get("industry") or info.get("sector") or "—")
        market_cap = info.get("marketCap")
        if market_cap:
            if market_cap >= 1_000_000_000_000:
                cap_str = f"{market_cap / 1_000_000_000_000:.2f} T"
            elif market_cap >= 1_000_000_000:
                cap_str = f"{market_cap / 1_000_000_000:.2f} B"
            else:
                cap_str = f"{market_cap / 1_000_000:.2f} M"
        else:
            cap_str = "—"
        c3.metric("市值", cap_str)

        st.divider()

        # Price
        st.subheader("Price")
        current_price = hist["Close"].iloc[-1]
        currency = info.get("currency", "")
        st.metric("最新收盤價", f"{current_price:.2f} {currency}")

        fig = px.line(
            hist.reset_index(),
            x="Date",
            y="Close",
            title=f"{symbol} — 近 30 個交易日收盤價",
            labels={"Close": f"收盤價 ({currency})", "Date": "日期"},
        )
        fig.update_traces(line_color="#1f77b4")
        st.plotly_chart(fig, use_container_width=True)
