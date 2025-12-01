# JPY/USD & GOOG Futuristic Charting App

A Streamlit-based financial charting application featuring a futuristic, dark-themed interface. It displays JPY/USD and GOOG charts with advanced technical indicators, including Super Bollinger Bands and Span Model (Ichimoku) according to Masaki Toshihiko's specifications.

## Features

- **Futuristic Dark Theme**: Deep space blue background with neon cyan and lime green accents.
- **Interactive Charts**: Powered by Plotly, supporting panning and zooming.
- **Technical Indicators**:
    - **Super Bollinger Bands**: ±1σ, ±2σ, ±3σ, SMA21, and Chikou Span.
    - **Span Model (Ichimoku)**: Tenkan-sen, Kijun-sen, Span A, Span B, and Chikou Span.
- **Multi-Asset & Multi-Timeframe**:
    - USD/JPY: 1-Hour, 4-Hour, Daily
    - GOOG: Daily
- **Optimized View**: Initial 52-point view with data limited to the last 156 points for performance.
- **Weekend Gaps Hidden**: Automatic removal of non-trading days for cleaner charts.

## Installation

1.  **Clone the repository**:
    ```bash
    git clone <repository-url>
    cd JPYUSD-chart
    ```

2.  **Create a virtual environment** (optional but recommended):
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows: venv\Scripts\activate
    ```

3.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

## Usage

Run the Streamlit application:

```bash
streamlit run app.py
```

The application will open in your default web browser.

## Dependencies

- streamlit
- yfinance
- pandas
- plotly
