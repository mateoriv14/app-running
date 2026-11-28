import streamlit as st
import pandas as pd
import os

# Configuration de la page (onglet du navigateur)
st.set_page_config(page_title="Mon Running", page_icon="🏃‍♂️")
mot_de_passe = st.text_input("🔐 Mot de passe pour accéder à l'application :", type="password")
# 3. Vérification (Remplace "MateoRunning2004" par le mot de passe que tu veux)
if mot_de_passe != "MateoRunning2004":
    st.warning("Accès restreint. Veuillez entrer le bon mot de passe.")
    st.stop() # C'est cette ligne magique qui empêche d'afficher la suite du site
# Titre principal
st.title("🏃‍♂️ Mon App de Course à Pied")

# Petit texte d'introduction
st.write("Bienvenue sur mon tableau de bord personnel. C'est ici que je vais suivre mes sorties et ma progression !")
st.header("📍 Mes dernières sorties")

# Création de fausses données pour commencer
donnees = {
    "Date": ["2023-10-01", "2023-10-05", "2023-10-10", "2023-10-15"],
    "Distance (km)": [5.2, 8.1, 5.0, 10.5],
    "Durée (min)": [28, 45, 26, 58]
}

# Transformation en tableau de données (DataFrame) avec Pandas
df = pd.DataFrame(donnees)

# Affichage du tableau dans l'application
st.dataframe(df, use_container_width=True)
# --- ÉTAPE 4 : GRAPHIQUES ---
st.header("📈 Ma Progression")

# Graphique de la distance (courbe)
st.subheader("Distance parcourue")
st.line_chart(df, x="Date", y="Distance (km)")

# Graphique de la durée (barres)
st.subheader("Temps de course")
st.bar_chart(df, x="Date", y="Durée (min)")

# --- ÉTAPE 5 : PLANIFICATION ET SAUVEGARDE CSV ---
st.header("🗓️ Planifier une prochaine course")

FICHIER_CSV = "planning_courses.csv"

# 1. Vérifier si le fichier existe déjà pour charger l'historique
if os.path.exists(FICHIER_CSV):
    df_planning = pd.read_csv(FICHIER_CSV)
else:
    # S'il n'existe pas, on crée un tableau vide avec nos colonnes
    df_planning = pd.DataFrame(columns=["Date", "Type", "Distance (km)", "Objectif (min)"])

# 2. Le formulaire de saisie
with st.form("form_planification", clear_on_submit=True):
    col1, col2 = st.columns(2)
    with col1:
        date_prevue = st.date_input("Date de la sortie")
        type_course = st.selectbox("Type d'entraînement", ["Footing", "Fractionné", "Sortie Longue", "Compétition"])
    with col2:
        distance_prevue = st.number_input("Distance visée (km)", min_value=0.0, step=0.5)
        objectif_temps = st.number_input("Objectif (minutes)", min_value=0, step=5)
        
    bouton_soumettre = st.form_submit_button("Ajouter à mon planning")

# 3. Action lors de la soumission
if bouton_soumettre:
    # Créer une nouvelle ligne avec les données du formulaire
    nouvelle_ligne = pd.DataFrame({
        "Date": [date_prevue.strftime("%Y-%m-%d")],
        "Type": [type_course],
        "Distance (km)": [distance_prevue],
        "Objectif (min)": [objectif_temps]
    })
    
    # Coller la nouvelle ligne en bas du tableau existant
    df_planning = pd.concat([df_planning, nouvelle_ligne], ignore_index=True)
    
    # Sauvegarder le tout dans le fichier CSV
    df_planning.to_csv(FICHIER_CSV, index=False)
    st.success("✅ Course sauvegardée dans le fichier CSV !")

# 4. Afficher le planning mis à jour
if not df_planning.empty:
    st.write("### 📋 Mon planning actuel")
    st.dataframe(df_planning, use_container_width=True)