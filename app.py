import streamlit as st
import pandas as pd
import os
from streamlit_calendar import calendar
from garminconnect import Garmin

# 1. Configuration 
st.set_page_config(page_title="Mon Running", page_icon="🏃‍♂️", layout="wide")

# 2. Mot de passe
mot_de_passe = st.text_input("🔐 Mot de passe pour accéder à l'application :", type="password")
if mot_de_passe != "MateoRunning2004":
    st.warning("Accès restreint. Veuillez entrer le bon mot de passe.")
    st.stop()

# 3. Initialisation de la mémoire (Session State) pour Garmin
if "garmin_client" not in st.session_state:
    st.session_state.garmin_client = None
if "df_sorties" not in st.session_state:
    st.session_state.df_sorties = pd.DataFrame() # Tableau vide par défaut

# 4. Chargement des données du planning CSV
FICHIER_CSV = "planning_courses.csv"
if os.path.exists(FICHIER_CSV):
    df_planning = pd.read_csv(FICHIER_CSV)
    df_planning = df_planning.fillna("-") 
else:
    df_planning = pd.DataFrame(columns=["Date", "Titre", "Type", "Terrain", "Distance (km)", "D+ (m)", "Objectif (min)"])

# 5. Le Menu de Navigation 
st.sidebar.title("🏃‍♂️ Menu")
menu = st.sidebar.radio("Où veux-tu aller ?", ["🏠 Accueil & Sorties", "📈 Ma Progression", "➕ Ajouter au planning", "📋 Mon Planning"])

# 6. Affichage dynamique
if menu == "🏠 Accueil & Sorties":
    st.title("🏃‍♂️ Mon App de Course à Pied")
    
    # Formulaire Garmin si non connecté
    if st.session_state.garmin_client is None:
        st.info("🔗 Connecte ton compte Garmin pour récupérer tes vraies données.")
        with st.form("form_garmin"):
            email_garmin = st.text_input("Adresse e-mail Garmin")
            mdp_garmin = st.text_input("Mot de passe Garmin", type="password")
            bouton_connexion = st.form_submit_button("Se connecter à Garmin")
            
        if bouton_connexion:
            if email_garmin and mdp_garmin:
                try:
                    client = Garmin(email_garmin, mdp_garmin)
                    client.login()
                    st.session_state.garmin_client = client
                    st.success("✅ Connexion réussie !")
                    st.rerun() 
                except Exception as e:
                    st.error("❌ Erreur de connexion. Vérifie tes identifiants.")
            else:
                st.warning("⚠️ Remplis les deux champs.")
                
    # Si connecté : on récupère et on affiche les données
    else:
        st.success("✅ Connecté à Garmin !")
        if st.button("Se déconnecter de Garmin"):
            st.session_state.garmin_client = None
            st.session_state.df_sorties = pd.DataFrame() # On vide la mémoire
            st.rerun()
            
        # Aspiration des données uniquement si le tableau est vide
        if st.session_state.df_sorties.empty:
            with st.spinner("⏳ Aspiration de tes dernières courses depuis Garmin..."):
                try:
                    # On demande les 30 dernières activités
                    activites = st.session_state.garmin_client.get_activities(0, 30)
                    liste_courses = []
                    
                    for act in activites:
                        # On filtre pour ne garder que la course (running ou trail)
                        type_activite = act.get("activityType", {}).get("typeKey", "")
                        if "running" in type_activite:
                            liste_courses.append({
                                "Date": act.get("startTimeLocal", "")[:10],
                                "Titre": act.get("activityName", "Sortie"),
                                "Distance (km)": round(act.get("distance", 0) / 1000, 2),
                                "Durée (min)": round(act.get("duration", 0) / 60, 1),
                                "FC Moyenne": act.get("averageHR", 0)
                            })
                            
                    st.session_state.df_sorties = pd.DataFrame(liste_courses)
                    st.rerun() # On rafraîchit pour afficher le tableau
                except Exception as e:
                    st.error("❌ Impossible de récupérer les activités.")
        
        # Affichage du vrai tableau Garmin
        if not st.session_state.df_sorties.empty:
            st.header("📍 Mes dernières sorties Garmin")
            st.dataframe(st.session_state.df_sorties, use_container_width=True)


elif menu == "📈 Ma Progression":
    st.title("📈 Ma Progression")
    
    if not st.session_state.df_sorties.empty:
        # 1. On prépare les dates
        df_prog = st.session_state.df_sorties.copy()
        df_prog["Date"] = pd.to_datetime(df_prog["Date"])
        
        # 2. On crée une étiquette de semaine (ex: "2023 - S42")
        df_prog["Semaine"] = df_prog["Date"].dt.strftime("%Y - S%V")
        
        # 3. On regroupe tout par semaine ! (Somme pour km/temps, Moyenne pour FC)
        df_hebdo = df_prog.groupby("Semaine").agg({
            "Distance (km)": "sum",
            "Durée (min)": "sum",
            "FC Moyenne": "mean"
        }).reset_index()
        
        # 4. On trie chronologiquement
        df_hebdo = df_hebdo.sort_values(by="Semaine")
        
        st.subheader("📏 Volume de Distance (km / semaine)")
        st.bar_chart(df_hebdo, x="Semaine", y="Distance (km)")
        
        st.subheader("⏱️ Volume de Temps (min / semaine)")
        st.bar_chart(df_hebdo, x="Semaine", y="Durée (min)")
        
        st.subheader("❤️ FC Moyenne par semaine")
        st.line_chart(df_hebdo, x="Semaine", y="FC Moyenne")
    else:
        st.info("⚠️ Va sur l'onglet 'Accueil & Sorties' pour connecter ton compte Garmin d'abord !")

elif menu == "➕ Ajouter au planning":
    st.title("➕ Ajouter au planning")
    choix = st.radio("Que veux-tu planifier ?", ["🏃‍♂️ Un entraînement", "🏆 Une course (Compétition)"])
    if choix == "🏃‍♂️ Un entraînement":
        with st.form("form_entrainement", clear_on_submit=True):
            col1, col2 = st.columns(2)
            with col1:
                date_prevue = st.date_input("Date de la sortie")
                type_course = st.selectbox("Type d'entraînement", ["Footing", "Fractionné", "Sortie Longue"])
            with col2:
                distance_prevue = st.number_input("Distance visée (km)", min_value=0.0, step=0.5)
                objectif_temps = st.number_input("Objectif (minutes)", min_value=0, step=5)
            bouton_soumettre = st.form_submit_button("Planifier l'entraînement")
        if bouton_soumettre:
            nouvelle_ligne = pd.DataFrame({"Date": [date_prevue.strftime("%Y-%m-%d")], "Titre": ["-"], "Type": [type_course], "Terrain": ["-"], "Distance (km)": [distance_prevue], "D+ (m)": ["-"], "Objectif (min)": [objectif_temps]})
            df_planning = pd.concat([df_planning, nouvelle_ligne], ignore_index=True)
            df_planning.to_csv(FICHIER_CSV, index=False)
            st.success("✅ Entraînement ajouté au planning !")

    elif choix == "🏆 Une course (Compétition)":
        terrain = st.selectbox("Quel type de terrain ?", ["Route", "Trail"])
        with st.form("form_course", clear_on_submit=True):
            titre_course = st.text_input("Nom de la course")
            col1, col2 = st.columns(2)
            with col1:
                date_prevue = st.date_input("Date de la course")
                distance_prevue = st.number_input("Distance (km)", min_value=0.0, step=0.5)
            with col2:
                objectif_temps = st.number_input("Objectif (minutes)", min_value=0, step=5)
                denivele = st.number_input("Dénivelé positif D+ (m)", min_value=0, step=50) if terrain == "Trail" else "-"
            bouton_soumettre = st.form_submit_button("Planifier la course")
        if bouton_soumettre:
            if titre_course == "":
                st.error("⚠️ N'oublie pas le nom de ta course !")
            else:
                nouvelle_ligne = pd.DataFrame({"Date": [date_prevue.strftime("%Y-%m-%d")], "Titre": [titre_course], "Type": ["Compétition"], "Terrain": [terrain], "Distance (km)": [distance_prevue], "D+ (m)": [denivele], "Objectif (min)": [objectif_temps]})
                df_planning = pd.concat([df_planning, nouvelle_ligne], ignore_index=True)
                df_planning.to_csv(FICHIER_CSV, index=False)
                st.success("✅ Course ajoutée !")

elif menu == "📋 Mon Planning":
    st.title("📋 Mon Planning")
    if not df_planning.empty:
        evenements = []
        for index, row in df_planning.iterrows():
            if row["Type"] == "Compétition":
                titre_evenement = f"🏆 {row['Titre']} ({row['Distance (km)']}km)"
                couleur = "#FF4B4B"
            else:
                titre_evenement = f"🏃‍♂️ {row['Type']} ({row['Distance (km)']}km)"
                couleur = "#32CD32"
                
            evenements.append({
                "title": titre_evenement,
                "start": row["Date"],
                "end": row["Date"],
                "color": couleur
            })
        options_calendrier = {
            "headerToolbar": {"left": "today prev,next", "center": "title", "right": "dayGridMonth,timeGridWeek,timeGridDay"},
            "initialView": "dayGridMonth",
            "locale": "fr",
        }
        calendar(events=evenements, options=options_calendrier)
        st.write("---")
        st.subheader("Détails des séances")
        st.dataframe(df_planning, use_container_width=True)
    else:
        st.info("Ton planning est vide.")