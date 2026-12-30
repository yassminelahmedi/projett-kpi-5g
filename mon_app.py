import pandas as pd
import streamlit as st

st.title("Mes KPI 5G")

data = pd.read_csv("kpi_5g_fr.csv")
st.dataframe(data)
cellule = st.selectbox("Choisir une cellule", data["cellule"].unique())
donnees_cellule = data[data["cellule"] == cellule]
st.line_chart(donnees_cellule, x="date", y="taux_coupure")
st.header("les cellules avec des problèmes")

problemes = data[
    (data["disponibilite"] < 99)
    | (data["taux_coupure"] > 2)
    | (data["debit_descendant"] < 100)
]

st.dataframe(problemes[["date", "cellule", "disponibilite", "taux_coupure", "debit_descendant"]])

#Corrélation
st.header("KPI corrélés au taux de coupure")
colonnes = ["taux_coupure", "disponibilite", "reussite_handover",
            "debit_descendant", "utilisation_prb", "interference", "cqi"]

correlation = donnees_cellule[colonnes].corr()["taux_coupure"].drop("taux_coupure")
kpi_lies = list(correlation[correlation.abs() > 0.7].index)
jours = donnees_cellule[donnees_cellule["taux_coupure"] > 2]

if jours.empty:
    st.success("Pas de coupures élevées dans cette cellule")
elif not kpi_lies:
    st.warning("Coupures élevées, mais aucun KPI fortement corrélé")
else:
    st.write("KPI corrélés :", ", ".join(kpi_lies))
    st.write("Les jours où les coupures sont élevées :")
    st.dataframe(jours[["date", "taux_coupure"] + kpi_lies], hide_index=True)

#Correction proposée
st.header("Correction proposée")
for i, ligne in problemes.iterrows():
    if ligne["disponibilite"] < 99:
        action = "Vérifier les alarmes, l'alimentation et la transmission"
    elif ligne["interference"] > -105:
        action = "Chercher la source d'interférence"
    elif ligne["utilisation_prb"] > 80:
        action = "Saturation : répartir la charge ou ajouter de la capacité"
    elif ligne["reussite_handover"] < 95:
        action = "Vérifier les cellules voisines et le handover"
    else:
        action = "Analyse plus poussée nécessaire"

    st.write(ligne["date"], "|", ligne["cellule"], "→", action)
    
