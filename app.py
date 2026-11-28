import streamlit as st
import pandas as pd
import os
from streamlit_calendar import calendar  # LE NOUVEL OUTIL !
from garminconnect import Garmin

# 1. Configuration 
st.set_page_config(page_title="Mon Running", page_icon="🏃‍♂️", layout="wide") # layout="wide" permet d'élargir la page pour que le calendrier prenne toute la place

# 2. Mot de passe
mot_de_passe = st.text_input("🔐 Mot de passe pour accéder à l'application :", type="password")
if mot_de_passe != "MateoRunning2004":
    st.warning("Accès restreint. Veuillez entrer le bon mot de passe.")
    st.stop()

# 3. Chargement des données 
donnees = {
    "Date": ["2023-10-01", "2023-10-05", "2023-10-10", "2023-10-15"],
    "Distance (km)": [5.2, 8.1, 5.0, 10.5],
    "Durée (min)": [28, 45, 26, 58]
}
df = pd.DataFrame(donnees)

FICHIER_CSV = "planning_courses.csv"
if os.path.exists(FICHIER_CSV):
    df_planning = pd.read_csv(FICHIER_CSV)
    df_planning = df_planning.fillna("-") 
else:
    df_planning = pd.DataFrame(columns=["Date", "Titre", "Type", "Terrain", "Distance (km)", "D+ (m)", "Objectif (min)"])


# 4. Le Menu de Navigation 
st.sidebar.title("🏃‍♂️ Menu")
menu = st.sidebar.radio("Où veux-tu aller ?", ["🏠 Accueil & Sorties", "📈 Ma Progression", "➕ Ajouter au planning", "📋 Mon Planning"])


# 5. Affichage dynamique
if menu == "🏠 Accueil & Sorties":
    st.title("🏃‍♂️ Mon App de Course à Pied")
    
    # 1. On vérifie si on est déjà connecté à Garmin dans la mémoire de l'app
    if "garmin_client" not in st.session_state:
        st.session_state.garmin_client = None

    # 2. Si on n'est PAS connecté, on affiche le formulaire Garmin
    if st.session_state.garmin_client is None:
        st.info("🔗 Connecte ton compte Garmin pour récupérer tes vraies données.")
        
        with st.form("form_garmin"):
            email_garmin = st.text_input("Adresse e-mail Garmin")
            mdp_garmin = st.text_input("Mot de passe Garmin", type="password")
            bouton_connexion = st.form_submit_button("Se connecter à Garmin")
            
        if bouton_connexion:
            if email_garmin and mdp_garmin:
                try:
                    # On tente la connexion
                    client = Garmin(email_garmin, mdp_garmin)
                    client.login()
                    # Si ça marche, on le sauvegarde en mémoire
                    st.session_state.garmin_client = client
                    st.success("✅ Connexion réussie !")
                    st.rerun() # On rafraîchit la page pour cacher le formulaire
                except Exception as e:
                    st.error("❌ Erreur de connexion. Vérifie tes identifiants ou ta connexion internet.")
            else:
                st.warning("⚠️ Remplis les deux champs.")
                
    # 3. Si on EST connecté, on affiche l'accueil
    else:
        st.success("✅ Connecté à Garmin !")
        if st.button("Se déconnecter de Garmin"):
            st.session_state.garmin_client = None
            st.rerun()
            
        st.write("Ici apparaîtront très bientôt tes vraies sorties, ta VO2max et tes prédictions de course !")

# NOUVEAU CALENDRIER ICI
elif menu == "📋 Mon Planning":
    st.title("📋 Mon Planning")
    
    if not df_planning.empty:
        # 1. On prépare les événements pour le calendrier
        evenements = []
        for index, row in df_planning.iterrows():
            # Définir le titre qui s'affichera dans la case
            if row["Type"] == "Compétition":
                titre_evenement = f"🏆 {row['Titre']} ({row['Distance (km)']}km)"
                couleur = "#FF4B4B" # Rouge pour les compétitions
            else:
                titre_evenement = f"🏃‍♂️ {row['Type']} ({row['Distance (km)']}km)"
                couleur = "#32CD32" # Vert pour les entraînements
                
            evenements.append({
                "title": titre_evenement,
                "start": row["Date"],
                "end": row["Date"],
                "color": couleur
            })

        # 2. On configure l'apparence du calendrier
        options_calendrier = {
            "headerToolbar": {
                "left": "today prev,next",
                "center": "title",
                "right": "dayGridMonth,timeGridWeek,timeGridDay" # Les 3 vues : Mois, Semaine, Jour
            },
            "initialView": "dayGridMonth", # Vue par défaut
            "locale": "fr", # On met le calendrier en français !
        }

        # 3. On affiche le calendrier
        calendar(events=evenements, options=options_calendrier)
        
        # On laisse quand même le tableau en dessous pour avoir les détails (Objectif temps, Dénivelé, etc.)
        st.write("---")
        st.subheader("Détails des séances")
        st.dataframe(df_planning, use_container_width=True)
        
    else:
        st.info("Ton planning est vide pour le moment. Va dans 'Ajouter au planning' pour commencer !")