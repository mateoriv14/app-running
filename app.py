import streamlit as st
import pandas as pd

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
# --- ÉTAPE 5 : PLANIFICATION ---
st.header("🗓️ Planifier une prochaine course")

# Création d'un formulaire
with st.form("form_planification", clear_on_submit=True):
    # On divise l'écran en deux colonnes pour que ce soit plus joli
    col1, col2 = st.columns(2)
    
    with col1:
        date_prevue = st.date_input("Date de la sortie")
        type_course = st.selectbox("Type d'entraînement", ["Footing", "Fractionné", "Sortie Longue", "Compétition"])
        
    with col2:
        distance_prevue = st.number_input("Distance visée (km)", min_value=0.0, step=0.5)
        objectif_temps = st.number_input("Objectif (minutes)", min_value=0, step=5)
        
    # Le bouton pour valider le formulaire
    bouton_soumettre = st.form_submit_button("Ajouter à mon planning")

# Action déclenchée quand on clique sur le bouton
if bouton_soumettre:
    st.success(f"Super ! Tu as prévu un(e) {type_course} de {distance_prevue} km le {date_prevue.strftime('%d/%m/%Y')}.")