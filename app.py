import streamlit as st
import pandas as pd

# 1. ALAPBEÁLLÍTÁSOK ÉS ADATBETÖLTÉS
st.set_page_config(page_title="EKG Metaadat Kereső", layout="wide")
st.title("🫀 EKG Adatbázis Kereső Platform")

df = pd.read_csv("ekg_adatbazis.csv", sep=";")

# 2. OLDALSÁV (SIDEBAR) ÉS SZŰRŐK ÉPÍTÉSE
st.sidebar.header("🔍 Keresési feltételek")

# A) Legördülő menü a betegségekhez
# Kigyűjtjük az összes egyedi betegséget az oszlopból
betegsegek_listaja = df['Fókuszbetegségek'].unique()
kivalasztott_betegseg = st.sidebar.multiselect("Válassz betegséget:", betegsegek_listaja)

# B) Csúszka az alanyok számához
min_alany = df['Alanyok száma'].min()
max_alany = df['Alanyok száma'].max()
kivalasztott_alany_szam = st.sidebar.slider(
    "Minimum alanyok száma:", 
    min_value=int(min_alany), 
    max_value=int(max_alany), 
    value=int(min_alany) # Alapértelmezetten a legkisebb értéken áll
)

# 3. A SZŰRÉSI LOGIKA (A motor közepe)
szurt_df = df.copy() # Létrehozunk egy másolatot, hogy az eredeti adat ne sérüljön

# Ha a felhasználó választott ki betegséget, akkor rászűrünk
if kivalasztott_betegseg:
    szurt_df = szurt_df[szurt_df['Fókuszbetegségek'].isin(kivalasztott_betegseg)]

# Rászűrünk a beállított minimum alany számra is
szurt_df = szurt_df[szurt_df['Alanyok száma'] >= kivalasztott_alany_szam]

# 4. EREDMÉNYEK MEGJELENÍTÉSE
st.subheader(f"Találatok száma: {len(szurt_df)}")
st.dataframe(szurt_df)