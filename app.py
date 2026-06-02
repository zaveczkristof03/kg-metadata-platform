import streamlit as st
import pandas as pd

# Oldal alapbeállításai
st.set_page_config(page_title="EKG Metaadat Kereső", layout="wide")

st.title("🫀 EKG Adatbázis Kereső Platform")
st.write("Üdvözöllek a platformon! Itt tudsz szűrni a nyílt EKG adatbázisok között.")

# Adatok betöltése a CSV fájlból
# Fontos: a sep=";" mondja meg a Pythonnak, hogy pontosvessző választja el az oszlopokat
df = pd.read_csv("ekg_adatbazis.csv", sep=";")

# A táblázat interaktív megjelenítése a weboldalon
st.dataframe(df)