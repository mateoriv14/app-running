import streamlit as st
import pandas as pd
import os

# 1. Configuration 
st.set_page_config(page_title="Mon Running", page_icon="🏃‍♂️")

# 2. Mot de passe
mot_de_passe = st.text_input("🔐 Mot de passe pour accéder à l'application :", type="password")
if mot_de_passe != "MateoRunning2004":
    st.warning("Accès restreint. Veuillez entrer le bon mot de passe.")
    st.stop()

# 3. Chargement des données 
# --- Données des dernières sorties ---
donnees = {
    "Date": ["2023-10-01", "2023-10-05", "2023-10-10", "2023-10-15"],
    "Distance (km)": [5.2, 8.1, 5.0, 10.5],
    "Durée (min)": [28, 45, 26, 58]
}
df = pd.DataFrame(donnees)

# --- Données du planning ---
FICHIER_CSV = "planning_courses.csv"
if os.path.exists(FICHIER_CSV):
    df_planning = pd.read_csv(FICHIER_CSV)
else:
    df_planning = pd.DataFrame(columns=["Date", "Type", "Distance (km)", "Objectif (min)"])


# 4. Le Menu de Navigation 
st.sidebar.title("🏃‍♂️ Menu")
# AJOUT DE LA 4ème RUBRIQUE ICI :
menu = st.sidebar.radio("Où veux-tu aller ?", ["🏠 Accueil & Sorties", "📈 Ma Progression", "➕ Planifier une course", "📋 Mon Planning"])


# 5. Affichage dynamique selon le choix du menu
if menu == "🏠 Accueil & Sorties":
    st.title("🏃‍♂️ Mon App de Course à Pied")
    st.write("Bienvenue sur mon tableau de bord personnel !")
    st.header("📍 Mes dernières sorties")
    st.dataframe(df, use_container_width=True)

elif menu == "📈 Ma Progression":
    st.title("📈 Ma Progression")
    st.subheader("Distance parcourue")
    st.line_chart(df, x="Date", y="Distance (km)")
    st.subheader("Temps de course")
    st.bar_chart(df, x="Date", y="Durée (min)")

elif menu == "➕ Planifier une course":
    st.title("➕ Planifier une course")
    
    with st.form("form_planification", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            date_prevue = st.date_input("Date de la sortie")
            type_course = st.selectbox("Type d'entraînement", ["Footing", "Fractionné", "Sortie Longue", "Compétition"])
        with col2:
            distance_prevue = st.number_input("Distance visée (km)", min_value=0.0, step=0.5)
            objectif_temps = st.number_input("Objectif (minutes)", min_value=0, step=5)
            
        bouton_soumettre = st.form_submit_button("Ajouter à mon planning")

    if bouton_soumettre:
        nouvelle_ligne = pd.DataFrame({
            "Date": [date_prevue.strftime("%Y-%m-%d")],
            "Type": [type_course],
            "Distance (km)": [distance_prevue],
            "Objectif (min)": [objectif_temps]
        })
        df_planning = pd.concat([df_planning, nouvelle_ligne], ignore_index=True)
        df_planning.to_csv(FICHIER_CSV, index=False)
        st.success("✅ Course sauvegardée ! Va dans '📋 Mon Planning' pour la voir.")

# NOUVELLE SECTION POUR AFFICHER LE PLANNING
elif menu == "📋 Mon Planning":
    st.title("📋 Mon Planning")
    
    if not df_planning.empty:
        st.dataframe(df_planning, use_container_width=True)
    else:
        st.info("Ton planning est vide pour le moment. Va dans 'Planifier une course' pour en ajouter une !")