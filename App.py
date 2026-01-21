import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go

# Konfiguracja strony
st.set_page_config(page_title="Bezpieczny Inwestor", layout="centered")

st.title("🛡️ Kalkulator Bezpiecznego Inwestora")
st.write("Strategia: Kupuj, gdy inni się boją (poniżej średniej).")

# Funkcja z pamięcią podręczną (zapobiega błędowi "Too Many Requests")

@st.cache_data(ttl=600)  # Pamiętaj dane przez 600 sekund (10 minut)
def pobierz_dane(symbol_aktywa):
    ticker = yf.Ticker(symbol_aktywa)
    # Pobieramy dane
    df = ticker.history(period="5y", interval="1wk")
    return df

# Pole do wpisywania
symbol = st.text_input("Wpisz symbol (np. BTC-USD, GLD, GOOG):", value="BTC-USD").upper()

# Poprawka dla złota (ludzie wpisują 'GOLD' a ticker to 'GC=F' lub 'GLD')
if symbol == "GOLD":
    st.warning("Dla złota wpisz symbol: GLD (fundusz) lub GC=F (kontrakty). Używam GLD.")
    symbol = "GLD"

if symbol:
    try:
        with st.spinner(f'Sprawdzam cenę {symbol}...'):
            # Używamy nowej funkcji z pamięcią
            data = pobierz_dane(symbol)
            
            if data.empty:
                st.error(f"Nie znaleziono symbolu '{symbol}'. Sprawdź pisownię na Yahoo Finance.")
            else:
                # --- LOGIKA MATEMATYCZNA ---
                current_price = data['Close'].iloc[-1]
                
                # Obliczanie średniej 200-tygodniowej (WMA 200)
                wma_200 = data['Close'].rolling(window=200).mean().iloc[-1]
                
                # Zabezpieczenie dla nowych aktywów (krótszych niż 4 lata)
                if pd.isna(wma_200):
                     wma_200 = data['Close'].min()

                risk_floor = wma_200
                
                # Sufit (ATH - Najwyższa cena w historii)
                ath = data['High'].max()
                reward_ceiling = max(ath, current_price * 1.1)
                
                # Risk / Reward
                upside = reward_ceiling - current_price
                downside = current_price - risk_floor
                
                # Wynik i Kolory
                if downside <= 0:
                    rr_ratio = 10.0
                    verdict = "OKAZJA ŻYCIA (Cena poniżej średniej!)"
                    color = "#21c354" # Zielony
                else:
                    rr_ratio = upside / downside
                
                    if rr_ratio > 3:
                        verdict = "OKAZJA (KUPUJ)"
                        color = "#21c354" # Zielony
                    elif rr_ratio > 1:
                        verdict = "NEUTRALNIE (CZEKAJ)"
                        color = "#ffa421" # Żółty
                    else:
                        verdict = "NIEOPŁACALNE (RYZYKO!)"
                        color = "#ff4b4b" # Czerwony

                # --- WYŚWIETLANIE ---
                st.metric(label="Aktualna Cena", value=f"${current_price:,.2f}")

                # Wykres
                fig = go.Figure(go.Indicator(
                    mode = "gauge+number",
                    value = rr_ratio,
                    title = {'text': "Wskaźnik Zysku do Ryzyka"},
                    gauge = {
                        'axis': {'range': [0, 5]},
                        'bar': {'color': "black"},
                        'steps': [
                            {'range': [0, 1], 'color': "#ff4b4b"},
                            {'range': [1, 3], 'color': "#ffa421"},
                            {'range': [3, 5], 'color': "#21c354"}
                        ],
                        'threshold': {
                            'line': {'color': "black", 'width': 4},
                            'thickness': 0.75,
                            'value': rr_ratio
                        }
                    }
                ))
                st.plotly_chart(fig, use_container_width=True)

                # Werdykt
                st.markdown(f"### Werdykt: <span style='color:{color}'>{verdict}</span>", unsafe_allow_html=True)
                
                # Liczby szczegółowe
                st.write("---")
                c1, c2 = st.columns(2)
                c1.metric("Bezpieczne Dno (Ryzyko)", f"${risk_floor:,.0f}", delta=f"-${downside:,.0f}", delta_color="inverse")
                c2.metric("Realny Szczyt (Zysk)", f"${reward_ceiling:,.0f}", delta=f"+${upside:,.0f}")

    except Exception as e:
        st.error(f"Błąd: {e}. Jeśli widzisz 'Rate limited', odczekaj 5 minut.")
