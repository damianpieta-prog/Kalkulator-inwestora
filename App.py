import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go

# Ustawienia strony (musi być na początku)
st.set_page_config(page_title="Bezpieczny Inwestor", layout="centered")

st.title("🛡️ Kalkulator Bezpiecznego Inwestora")
st.write("Strategia oparta na matematyce i cyklach rynkowych.")

# 1. Pole do wpisania symbolu
symbol = st.text_input("Wpisz symbol (np. BTC-USD, GOOG, GLD):", value="BTC-USD").upper()

if symbol:
    try:
        with st.spinner('Pobieram dane...'):
            # Pobierz dane (5 lat)
            ticker = yf.Ticker(symbol)
            data = ticker.history(period="5y", interval="1wk")
            
            if data.empty:
                st.error("Nie znaleziono symbolu. Spróbuj np. BTC-USD dla Bitcoina.")
            else:
                # Ostatnia cena
                current_price = data['Close'].iloc[-1]
                
                # Obliczenia: 200 WMA (Podłoga)
                wma_200 = data['Close'].rolling(window=200).mean().iloc[-1]
                
                # Jeśli aktywo jest młode i nie ma 200 tygodni, użyj min z ostatniego roku
                if pd.isna(wma_200):
                     wma_200 = data['Close'].min()

                risk_floor = wma_200
                
                # Obliczenia: Sufit (ATH)
                ath = data['High'].max()
                # Jeśli przebiliśmy ATH, sufit to 110% ceny (konserwatywnie)
                reward_ceiling = max(ath, current_price * 1.1)
                
                # Risk / Reward
                upside = reward_ceiling - current_price
                downside = current_price - risk_floor
                
                # Zabezpieczenie przed dzieleniem przez zero
                if downside <= 0:
                    rr_ratio = 10.0 # Super okazja, cena poniżej średniej
                    verdict = "OKAZJA ŻYCIA (Cena pod średnią!)"
                    color = "green"
                else:
                    rr_ratio = upside / downside
                
                    if rr_ratio > 3:
                        verdict = "OKAZJA (KUPUJ)"
                        color = "green"
                    elif rr_ratio > 1:
                        verdict = "NEUTRALNIE (CZEKAJ)"
                        color = "yellow"
                    else:
                        verdict = "NIEOPŁACALNE (RYZYKO!)"
                        color = "red"

                # WYŚWIETLANIE WYNIKÓW
                st.metric(label="Aktualna Cena", value=f"${current_price:,.2f}")

                # Wykres Zegarowy (Gauge)
                fig = go.Figure(go.Indicator(
                    mode = "gauge+number",
                    value = rr_ratio,
                    title = {'text': "Risk / Reward Ratio"},
                    gauge = {
                        'axis': {'range': [0, 5]},
                        'bar': {'color': "black"},
                        'steps': [
                            {'range': [0, 1], 'color': "#ff4b4b"},   # Czerwony
                            {'range': [1, 3], 'color': "#ffa421"},   # Żółty
                            {'range': [3, 5], 'color': "#21c354"}    # Zielony
                        ],
                        'threshold': {
                            'line': {'color': "black", 'width': 4},
                            'thickness': 0.75,
                            'value': rr_ratio
                        }
                    }
                ))
                st.plotly_chart(fig)

                st.subheader(f"Werdykt: :{color}[{verdict}]")
                
                # Tabela szczegółów
                col1, col2 = st.columns(2)
                with col1:
                    st.info(f"📉 **Bezpieczne Dno (Risk):**\n\n ${risk_floor:,.2f}\n\n(To średnia 200-tygodniowa)")
                with col2:
                    st.success(f"📈 **Realny Sufit (Reward):**\n\n ${reward_ceiling:,.2f}\n\n(To historyczny szczyt)")
                
                st.write("---")
                st.caption(f"Ryzykujesz ${downside:,.0f}, by zyskać ${upside:,.0f}.")

    except Exception as e:
        st.error(f"Wystąpił błąd: {e}")
