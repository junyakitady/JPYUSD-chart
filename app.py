import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta

# Set page config for dark theme
st.set_page_config(layout="wide", page_title="JPY/USD Chart", page_icon="📈")

# Custom CSS for black-based futuristic design
st.markdown("""
<style>
    .reportview-container {
        background: #000000;
        color: #00ff00;
    }
    .main {
        background: #000000;
        color: #00ff00;
    }
    h1, h2, h3 {
        color: #00ffff !important;
        font-family: 'Courier New', Courier, monospace;
        text-shadow: 0 0 10px #00ffff;
    }
    .stApp {
        background-color: #000000;
    }
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# Reduced header
st.markdown("<h3 style='text-align: center; color: #00ffff;'>JPY/USD & GOOG - Candlesticks Analysis</h3>", unsafe_allow_html=True)

# Toggles under the title
col_t1, col_t2 = st.columns(2)
with col_t1:
    show_sb = st.checkbox("Show Super Bollinger", value=True)
with col_t2:
    show_span = st.checkbox("Show Span Model", value=True)

@st.cache_data(ttl=300)
def get_data(ticker, period, interval):
    data = yf.download(ticker, period=period, interval=interval)
    # Handle MultiIndex columns if present
    if isinstance(data.columns, pd.MultiIndex):
        data.columns = data.columns.get_level_values(0)
    return data

def calculate_indicators(df):
    # Super Bollinger (21 periods)
    df['SMA21'] = df['Close'].rolling(window=21).mean()
    df['STD21'] = df['Close'].rolling(window=21).std()
    df['SB_P1'] = df['SMA21'] + df['STD21']
    df['SB_M1'] = df['SMA21'] - df['STD21']
    df['SB_P2'] = df['SMA21'] + 2 * df['STD21']
    df['SB_M2'] = df['SMA21'] - 2 * df['STD21']
    df['SB_P3'] = df['SMA21'] + 3 * df['STD21']
    df['SB_M3'] = df['SMA21'] - 3 * df['STD21']
    # Chikou Span for Super Bollinger (21 periods)
    df['SB_Chikou'] = df['Close'].shift(-21)
    
    # Span Model (Masaki Toshihiko spec)
    # Tenkan-sen (9-period high + low)/2
    period9_high = df['High'].rolling(window=9).max()
    period9_low = df['Low'].rolling(window=9).min()
    df['Tenkan'] = (period9_high + period9_low) / 2
    
    # Kijun-sen (26-period high + low)/2
    period26_high = df['High'].rolling(window=26).max()
    period26_low = df['Low'].rolling(window=26).min()
    df['Kijun'] = (period26_high + period26_low) / 2
    
    # Span A (shifted 26 periods forward)
    df['SpanA'] = ((df['Tenkan'] + df['Kijun']) / 2).shift(26)
    
    # Span B (52-period high + low)/2, shifted 26 periods forward
    period52_high = df['High'].rolling(window=52).max()
    period52_low = df['Low'].rolling(window=52).min()
    df['SpanB'] = ((period52_high + period52_low) / 2).shift(26)
    
    # Chikou Span for Span Model (26 periods)
    df['Span_Chikou'] = df['Close'].shift(-26)
    
    return df

def create_chart(df, title, show_sb, show_span):
    fig = go.Figure()

    # Span Model Cloud
    if show_span:
        fig.add_trace(go.Scatter(x=df.index, y=df['SpanA'], line=dict(width=0), showlegend=False))
        fig.add_trace(go.Scatter(x=df.index, y=df['SpanB'], line=dict(width=0), fill='tonexty', fillcolor='rgba(128, 128, 128, 0.25)', name='Span Cloud')) # Gray cloud
        # Chikou Span for Span Model
        fig.add_trace(go.Scatter(x=df.index, y=df['Span_Chikou'], line=dict(color='#34A853', width=1), name='Span Chikou')) # Neon Lime Green

    # Super Bollinger Bands
    if show_sb:
        for col, color, name in [('SB_P3', '#004EB2', '+3σ'), # Neon Magenta
                                 ('SB_P2', '#158ABC', '+2σ'), # Sky Blue
                                 ('SB_P1', '#1967D2', '+1σ'), # Sky Blue
                                 ('SMA21', '#FBBC04', 'SMA21'), # Lime Yellow
                                 ('SB_M1', '#1967D2', '-1σ'),
                                 ('SB_M2', '#158ABC', '-2σ'),
                                 ('SB_M3', '#004EB2', '-3σ')]:
            fig.add_trace(go.Scatter(x=df.index, y=df[col], line=dict(color=color, width=1, dash='dash'), name=name))
        # Chikou Span for Super Bollinger
        fig.add_trace(go.Scatter(x=df.index, y=df['SB_Chikou'], line=dict(color='#34A853', width=1), name='SB Chikou')) # Neon Lime Green

    # Candlestick with Red/Blue colors
    fig.add_trace(go.Candlestick(x=df.index,
                    open=df['Open'],
                    high=df['High'],
                    low=df['Low'],
                    close=df['Close'],
                    name='Price',
                    increasing_line_color='#EE675C', decreasing_line_color='#1967D2',
                    increasing_fillcolor='#EE675C', decreasing_fillcolor='#1967D2'))

    # Initial View: Last 52 points
    if len(df) > 52:
        initial_range = [df.index[-52], df.index[-1]]
    else:
        initial_range = [df.index[0], df.index[-1]]

    fig.update_layout(
        title=dict(text=title, font=dict(color='#00FFFF', size=16)), # Neon Cyan Title
        plot_bgcolor='#050A1F', # Deep Space Blue
        paper_bgcolor='#050A1F',
        font=dict(color='#A0E7FF'), # Light Blue Text
        dragmode='pan', # Enable panning for scrolling
        xaxis=dict(
            gridcolor='#1A2A4F', # Hex Grid Color
            rangeslider=dict(visible=False), # Hide rangeslider
            range=initial_range,
            rangebreaks=[
                dict(bounds=["sat", "mon"]), # hide weekends
            ]
        ),
        yaxis=dict(gridcolor='#1A2A4F', side='right', autorange=True), # Hex Grid Color
        height=400, # Reduced height for 2x2 layout
        margin=dict(l=10, r=10, t=30, b=10),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(size=10)),
        showlegend=False
    )
    return fig

# Fetch data for different timeframes
with st.spinner('Fetching data...'):
    # Daily USD/JPY
    df_daily = get_data("USDJPY=X", period="1y", interval="1d")
    df_daily = calculate_indicators(df_daily)
    
    # 1-Hour USD/JPY
    df_1h = get_data("USDJPY=X", period="60d", interval="1h")
    df_1h = calculate_indicators(df_1h)
    
    # 4-Hour USD/JPY (Resampled from 1-Hour)
    df_4h = df_1h.resample('4H').agg({
        'Open': 'first',
        'High': 'max',
        'Low': 'min',
        'Close': 'last',
        'Volume': 'sum'
    }).dropna()
    df_4h = calculate_indicators(df_4h)

    # GOOG (Daily)
    df_goog = get_data("GOOG", period="1y", interval="1d")
    df_goog = calculate_indicators(df_goog)

# 2x2 Layout
col1, col2 = st.columns(2)

with col1:
    st.plotly_chart(create_chart(df_1h.tail(156), "USD/JPY 1-Hour", show_sb, show_span), use_container_width=True)
    st.plotly_chart(create_chart(df_daily.tail(156), "USD/JPY Daily", show_sb, show_span), use_container_width=True)

with col2:
    st.plotly_chart(create_chart(df_4h.tail(156), "USD/JPY 4-Hour", show_sb, show_span), use_container_width=True)
    st.plotly_chart(create_chart(df_goog.tail(156), "GOOG Daily", show_sb, show_span), use_container_width=True)
