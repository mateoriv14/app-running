import streamlit as st
import pandas as pd
import os
from streamlit_calendar import calendar
from garminconnect import Garmin
@st.cache_resource
def connecter_garmin(email, mdp):
    client = Garmin(email, mdp)
    client.login()
    return client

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
# 4b. Chargement des données de sensations (RPE)
FICHIER_RPE = "rpe_sensations.csv"
if os.path.exists(FICHIER_RPE):
    df_rpe = pd.read_csv(FICHIER_RPE)
else:
    df_rpe = pd.DataFrame(columns=["Date", "RPE", "Ressenti"])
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
                    client = connecter_garmin(email_garmin, mdp_garmin)
                    st.session_state.garmin_client = client
                    st.success("✅ Connexion réussie !")
                    st.rerun() 
                except Exception as e:
                    st.error(f"❌ Blocage Garmin. Détail technique : {e}")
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
                # On affiche la VRAIE erreur envoyée par Garmin
                    st.error(f"❌ Blocage Garmin. Détail technique : {e}")
        # Affichage du vrai tableau Garmin
        # --- NOUVEAU : LE TABLEAU DE BORD DES 3 SECONDES ---
        # --- LE TABLEAU DE BORD DES 3 SECONDES (AVEC COMPTE À REBOURS) ---
        if not st.session_state.df_sorties.empty:
            st.header("⚡ Coup d'œil sur ma semaine")
            
            aujourd_hui = pd.Timestamp.now().normalize()
            
            # 1. Calcul du volume hebdomadaire
            debut_semaine = aujourd_hui - pd.Timedelta(days=aujourd_hui.dayofweek)
            df_g = st.session_state.df_sorties.copy()
            df_g["Date_dt"] = pd.to_datetime(df_g["Date"])
            km_cette_semaine = df_g[df_g["Date_dt"] >= debut_semaine]["Distance (km)"].sum()
            objectif_hebdo = 40.0 
            
            # 2. Préparation du planning
            df_p = df_planning.copy()
            df_p["Date_dt"] = pd.to_datetime(df_p["Date"])
            
            # 3. Le Compte à Rebours (Recherche de la prochaine Compétition)
            df_comp = df_p[df_p["Type"] == "Compétition"]
            prochaines_comp = df_comp[df_comp["Date_dt"] >= aujourd_hui].sort_values("Date_dt")
            
            if not prochaines_comp.empty:
                prochaine_course = prochaines_comp.iloc[0]
                jours_restants = (prochaine_course["Date_dt"] - aujourd_hui).days
                
                if jours_restants == 0:
                    st.error(f"🔥 C'est le grand jour : **{prochaine_course['Titre']}** ! Donne tout ! 🔥")
                else:
                    st.warning(f"🏁 **J-{jours_restants}** avant l'objectif : **{prochaine_course['Titre']}** !")
            
            # 4. Affichage des deux colonnes (Volume et Prochaine séance)
            prochaines_seances = df_p[df_p["Date_dt"] >= aujourd_hui].sort_values("Date_dt")
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("🏃‍♂️ Volume Hebdo")
                st.metric(label="Kilomètres courus (depuis lundi)", value=f"{km_cette_semaine:.1f} km", delta=f"Objectif : {objectif_hebdo} km", delta_color="off")
                progression = min(km_cette_semaine / objectif_hebdo, 1.0)
                st.progress(progression)
                
            with col2:
                st.subheader("🔜 Prochaine séance")
                if not prochaines_seances.empty:
                    prochaine = prochaines_seances.iloc[0]
                    date_fmt = prochaine["Date_dt"].strftime("%d/%m")
                    st.info(f"📅 **{date_fmt}** : {prochaine['Type']} ({prochaine['Distance (km)']} km)\n\n🎯 Objectif : {prochaine['Objectif (min)']} min")
                else:
                    st.success("😴 Ton planning est vide. Place à la récupération !")

            st.write("---") 
            
            # Affichage du vrai tableau Garmin complet en dessous
            st.subheader("📍 Historique de mes sorties")
            st.dataframe(st.session_state.df_sorties, use_container_width=True)
    # --- NOUVEAU : FORMULAIRE DE SENSATIONS (RPE) ---
        if not st.session_state.df_sorties.empty:
            st.write("---")
            st.subheader("🧠 Noter ma dernière sortie")
            
            liste_dates = st.session_state.df_sorties["Date"].tolist()
            liste_titres = st.session_state.df_sorties["Titre"].tolist()
            options_sorties = [f"{d} - {t}" for d, t in zip(liste_dates, liste_titres)]
            
            with st.form("form_rpe", clear_on_submit=True):
                sortie_choisie = st.selectbox("Sélectionne la sortie à noter :", options_sorties)
                note_rpe = st.slider("Note d'effort (1 = Balade tranquille, 10 = Épuisement total)", 1, 10, 5)
                ressenti = st.selectbox("Comment te sentais-tu ?", ["Aérien / Excellentes jambes", "Normal", "Lourd / Jambes dures", "Douleurs / Courbatures"])
                bouton_rpe = st.form_submit_button("Enregistrer ma sensation")
                
            if bouton_rpe:
                date_choisie = sortie_choisie.split(" - ")[0] # On extrait juste la date
                # On supprime l'ancienne note si elle existait pour éviter les doublons
                df_rpe = df_rpe[df_rpe["Date"] != date_choisie]
                nouvelle_sensation = pd.DataFrame({"Date": [date_choisie], "RPE": [note_rpe], "Ressenti": [ressenti]})
                df_rpe = pd.concat([df_rpe, nouvelle_sensation], ignore_index=True)
                df_rpe.to_csv(FICHIER_RPE, index=False)
                st.success("✅ Sensation enregistrée !")
                st.rerun()
elif menu == "📈 Ma Progression":
    st.title("📈 Ma Progression")
    
    # 1. On vérifie si on est connecté à Garmin
    if st.session_state.garmin_client is None:
        st.info("⚠️ Va sur l'onglet 'Accueil & Sorties' pour connecter ton compte Garmin d'abord !")
    else:
        # --- NOUVEAU : Les 5 compteurs de niveau en haut ---
        st.subheader("🔥 Ma Condition Physique")
        with st.spinner("⏳ Récupération de ta VO2Max et de tes prédictions..."):
            try:
                aujourd_hui = pd.Timestamp.now().strftime("%Y-%m-%d")
                
                # A. Récupération des Prédictions en PREMIER
                predictions = st.session_state.garmin_client.get_race_predictions()
                data_pred = {}
                if isinstance(predictions, list) and len(predictions) > 0:
                    data_pred = predictions[0]
                elif isinstance(predictions, dict):
                    data_pred = predictions
                
                # B. Récupération de la VO2 Max (avec triple sécurité)
                max_metrics = st.session_state.garmin_client.get_max_metrics(aujourd_hui)
                data_vo2 = {}
                if isinstance(max_metrics, list) and len(max_metrics) > 0:
                    data_vo2 = max_metrics[0]
                elif isinstance(max_metrics, dict):
                    data_vo2 = max_metrics

                # On fouille partout où Garmin pourrait l'avoir rangée :
                vo2_val = (
                    data_vo2.get("vo2MaxPreciseValue") or 
                    data_vo2.get("vo2MaxValue") or 
                    data_pred.get("vo2Max")
                )
                
                vo2max_texte = str(round(float(vo2_val), 1)) if vo2_val else "--"

                # C. Formatage des temps 
                def formater_temps(secondes):
                    if not secondes: return "--:--"
                    h = int(secondes // 3600)
                    m = int((secondes % 3600) // 60)
                    s = int(secondes % 60)
                    if h > 0:
                        return f"{h}h {m:02d}m {s:02d}s"
                    return f"{m}m {s:02d}s"

                temps_5k = formater_temps(data_pred.get("time5K"))
                temps_10k = formater_temps(data_pred.get("time10K"))
                temps_semi = formater_temps(data_pred.get("timeHalfMarathon"))
                temps_marathon = formater_temps(data_pred.get("timeMarathon"))            
                # C. Affichage
                col1, col2, col3, col4, col5 = st.columns(5)
                col1.metric("VO2 Max 🫁", vo2max_texte)
                col2.metric("🎯 5 km", temps_5k)
                col3.metric("🎯 10 km", temps_10k)
                col4.metric("🎯 Semi", temps_semi)
                col5.metric("🎯 Marathon", temps_marathon)
                
            except Exception as e:
                # ICI : On affiche la VRAIE erreur pour savoir ce qui cloche !
                st.warning(f"Impossible de récupérer les données Garmin. Détail technique : {e}")
        st.write("---") # Ligne de séparation esthétique
        
        # --- Les Graphiques par semaine que tu as déjà ---
        if not st.session_state.df_sorties.empty:
            df_prog = st.session_state.df_sorties.copy()
            df_prog["Date"] = pd.to_datetime(df_prog["Date"])
            df_prog["Semaine"] = df_prog["Date"].dt.strftime("%Y - S%V")
            
            df_hebdo = df_prog.groupby("Semaine").agg({
                "Distance (km)": "sum",
                "Durée (min)": "sum",
                "FC Moyenne": "mean"
            }).reset_index()
            df_hebdo = df_hebdo.sort_values(by="Semaine")
            
            st.subheader("📏 Volume de Distance (km / semaine)")
            st.bar_chart(df_hebdo, x="Semaine", y="Distance (km)")
            
            st.subheader("⏱️ Volume de Temps (min / semaine)")
            st.bar_chart(df_hebdo, x="Semaine", y="Durée (min)")
            
            st.subheader("❤️ FC Moyenne par semaine")
            st.line_chart(df_hebdo, x="Semaine", y="FC Moyenne")
    # --- NOUVEAU : CROISEMENT RPE / GARMIN ---
            st.write("---")
            st.subheader("🧠 Suivi de la fatigue (Surentraînement)")
            st.info("Croisement de tes données Garmin (Fréquence Cardiaque) avec ton ressenti humain (RPE).")
            
            # On fusionne les sorties Garmin et tes notes RPE grâce à la date de la course
            df_fatigue = pd.merge(st.session_state.df_sorties, df_rpe, on="Date", how="inner")
            
            if not df_fatigue.empty:
                df_fatigue = df_fatigue.sort_values(by="Date")
                df_graphique = df_fatigue.set_index("Date")
                
                col_f1, col_f2 = st.columns(2)
                with col_f1:
                    st.write("**Évolution de l'effort perçu (RPE 1-10)**")
                    st.bar_chart(df_graphique["RPE"])
                with col_f2:
                    st.write("**Fréquence Cardiaque Moyenne (BPM)**")
                    st.line_chart(df_graphique["FC Moyenne"], color="#FF4B4B")
                    
                # Tableau récapitulatif avec les commentaires
                st.dataframe(df_fatigue[["Date", "Titre", "RPE", "Ressenti", "FC Moyenne"]], use_container_width=True)
            else:
                st.warning("Ajoute des notes de sensations dans 'Accueil & Sorties' pour générer ton profil de fatigue !")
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