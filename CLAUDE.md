# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
# 啟動開發伺服器
uv run streamlit run app.py

# 安裝依賴
uv sync

# 新增套件
uv add <package>
```

Streamlit 預設監聽 `http://localhost:8501`，若被佔用則依序嘗試 8502、8503。

## Architecture

這是一個單檔 Streamlit 應用，整個邏輯都在 `app.py`（約 80 行）。

**資料流：**
1. 使用者在 text input 輸入 ticker symbol，點擊 Submit
2. Submit 觸發時，將 symbol 寫入 `st.session_state["symbol"]`，並將 `st.session_state["data"]` 清為 `None`（強制刷新）
3. 若 `data` 為 `None`，呼叫 `yfinance.Ticker(symbol)` 取得 `info`（公司基本資料）與 `history(period="35d").tail(30)`（近 30 個交易日歷史價格）
4. 成功後將結果存回 `st.session_state["data"]`，後續 re-run 直接讀取快取
5. 若 `hist` 為空（無效代碼），顯示中文 `st.error` 並呼叫 `st.stop()`

**顯示層：**
- Company Info section：三欄 `st.metric`（公司名稱、產業、市值）
- Price section：最新收盤價 `st.metric` + Plotly Express 折線圖

**支援市場：** 美股（`AAPL`）、台股（`2330.TW`）等所有 yfinance 支援的 symbol。

## Key Decisions

- **無路由/多頁**：刻意保持單頁，所有功能在 `app.py` 完成
- **Session state 快取**：每次 Submit 清空 `data`，避免殘留前次結果；頁面 re-run 時不重複呼叫 API
- **UI 語言**：介面標籤（公司名稱、產業、市值、最新收盤價、錯誤提示）使用繁體中文
