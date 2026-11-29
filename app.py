import streamlit as st
import pandas as pd
import os
from streamlit_calendar import calendar
from garminconnect import Garmin

# ==========================================
# 1. CONFIGURATION ET DESIGN PROFESSIONNEL
# ==========================================
st.set_page_config(page_title="Mon Running", page_icon="🏃‍♂️", layout="wide")

# Injection CSS : Cacher les éléments Streamlit et GROSSIR le menu latéral
st.markdown("""
    <style>
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        /* J'ai supprimé la ligne 'header' ici pour que tu puisses ouvrir le menu ! */
        
        /* Remonter le contenu tout en haut de l'écran */
        .block-container { 
            padding-top: 2rem; 
            padding-bottom: 2rem; 
        }
        
        /* GROSSIR LE MENU LATÉRAL POUR LES DOIGTS SUR MOBILE */
        [data-testid="stSidebar"] div[role="radiogroup"] p {
            font-size: 1.6rem !important; 
            padding: 12px 0px; 
            font-weight: bold;
        }
    </style>
""", unsafe_allow_html=True)

# ==========================================
# 2. INITIALISATION ET SÉCURITÉ INVISIBLE
# ==========================================
# On mémorise si l'application est déverrouillée pour cacher le mot de passe
if "app_deverouillee" not in st.session_state:
    st.session_state.app_deverouillee = False

# Si ce n'est pas déverrouillé, on affiche la demande et on bloque le reste
if not st.session_state.app_deverouillee:
    st.title("🔒 App Privée")
    mot_de_passe = st.text_input("🔐 Mot de passe :", type="password")
    if mot_de_passe == "Celia2001*":
        st.session_state.app_deverouillee = True
        st.rerun() # On rafraîchit la page : le champ de mot de passe va disparaître !
    elif mot_de_passe != "":
        st.warning("Mot de passe incorrect.")
    st.stop() # On empêche le chargement du reste de l'appli

@st.cache_resource
def connecter_garmin(email, mdp):
    client = Garmin(email, mdp)
    client.login()
    return client

if "garmin_client" not in st.session_state:
    st.session_state.garmin_client = None
if "df_sorties" not in st.session_state:
    st.session_state.df_sorties = pd.DataFrame() 

# ==========================================
# 3. CHARGEMENT DES BASES DE DONNÉES (CSV)
# ==========================================
FICHIER_CSV = "planning_courses.csv"
if os.path.exists(FICHIER_CSV):
    df_planning = pd.read_csv(FICHIER_CSV)
    df_planning = df_planning.fillna("-") 
else:
    df_planning = pd.DataFrame(columns=["Date", "Titre", "Type", "Terrain", "Distance (km)", "D+ (m)", "Objectif (min)"])

FICHIER_RPE = "rpe_sensations.csv"
if os.path.exists(FICHIER_RPE):
    df_rpe = pd.read_csv(FICHIER_RPE)
else:
    df_rpe = pd.DataFrame(columns=["Date", "RPE", "Ressenti"])

# ==========================================
# 4. BARRE DE NAVIGATION LATÉRALE (XXL)
# ==========================================
# ==========================================
# 4. BARRE DE NAVIGATION LATÉRALE (XXL)
# ==========================================
st.sidebar.title("🏃‍♂️ Menu")
menu = st.sidebar.radio(
    "Où veux-tu aller ?", 
    ["🏠 Accueil", "📈 Évolution", "➕ Planifier", "📋 Planning", "🏔️ Inspirations Trail"],
    label_visibility="collapsed"
)
# ==========================================
# 5. LOGIQUE DES PAGES
# ==========================================

# ----------------------------------
# PAGE 1 : ACCUEIL & TABLEAU DE BORD
# ----------------------------------
if menu == "🏠 Accueil":
    st.title("🏃‍♂️ Dashboard Running")
    
    # Section Connexion
    if st.session_state.garmin_client is None:
        with st.form("form_garmin"):
            email_garmin = st.text_input("Adresse e-mail Garmin")
            mdp_garmin = st.text_input("Mot de passe Garmin", type="password")
            if st.form_submit_button("Se synchroniser avec Garmin"):
                if email_garmin and mdp_garmin:
                    try:
                        st.session_state.garmin_client = connecter_garmin(email_garmin, mdp_garmin)
                        st.success("✅ Connexion réussie !")
                        st.rerun() 
                    except Exception as e:
                        st.error(f"❌ Blocage Garmin. Détail technique : {e}")
                else:
                    st.warning("⚠️ Remplis les deux champs.")
    else:
        # Aspiration des données
        if st.session_state.df_sorties.empty:
            with st.spinner("⏳ Aspiration des dernières courses..."):
                try:
                    activites = st.session_state.garmin_client.get_activities(0, 30)
                    liste_courses = []
                    for act in activites:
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
                    st.rerun()
                except Exception as e:
                    st.error(f"❌ Erreur de synchronisation : {e}")

        # Le Tableau de bord des 3 secondes
        if not st.session_state.df_sorties.empty:
            aujourd_hui = pd.Timestamp.now().normalize()
            
            # Calcul du volume de la semaine
            debut_semaine = aujourd_hui - pd.Timedelta(days=aujourd_hui.dayofweek)
            df_g = st.session_state.df_sorties.copy()
            df_g["Date_dt"] = pd.to_datetime(df_g["Date"])
            km_cette_semaine = df_g[df_g["Date_dt"] >= debut_semaine]["Distance (km)"].sum()
            objectif_hebdo = 40.0 # Ton objectif kilométrique
            
            # Compte à rebours Compétition
            df_p = df_planning.copy()
            df_p["Date_dt"] = pd.to_datetime(df_p["Date"])
            prochaines_comp = df_p[(df_p["Type"] == "Compétition") & (df_p["Date_dt"] >= aujourd_hui)].sort_values("Date_dt")
            
            if not prochaines_comp.empty:
                prochaine_course = prochaines_comp.iloc[0]
                jours_restants = (prochaine_course["Date_dt"] - aujourd_hui).days
                if jours_restants == 0:
                    st.error(f"🔥 C'est le grand jour : **{prochaine_course['Titre']}** ! Donne tout ! 🔥")
                else:
                    st.warning(f"🏁 **J-{jours_restants}** avant l'objectif : **{prochaine_course['Titre']}** !")
            
            # Affichage côte à côte
            col1, col2 = st.columns(2)
            with col1:
                st.metric(label="Volume Hebdo", value=f"{km_cette_semaine:.1f} km", delta=f"Objectif : {objectif_hebdo} km", delta_color="off")
                st.progress(min(km_cette_semaine / objectif_hebdo, 1.0))
            with col2:
                prochaines_seances = df_p[df_p["Date_dt"] >= aujourd_hui].sort_values("Date_dt")
                if not prochaines_seances.empty:
                    prochaine = prochaines_seances.iloc[0]
                    st.info(f"🔜 **{prochaine['Date_dt'].strftime('%d/%m')}** : {prochaine['Type']}\n\n📏 {prochaine['Distance (km)']} km | 🎯 {prochaine['Objectif (min)']} min")
                else:
                    st.success("😴 Aucune séance prévue.")

            st.write("---")
            
            # Formulaire RPE (Sensations post-course)
            st.subheader("🧠 Noter ma dernière sortie")
            liste_dates = st.session_state.df_sorties["Date"].tolist()
            liste_titres = st.session_state.df_sorties["Titre"].tolist()
            options_sorties = [f"{d} - {t}" for d, t in zip(liste_dates, liste_titres)]
            
            with st.form("form_rpe", clear_on_submit=True):
                sortie_choisie = st.selectbox("Sélectionne la sortie :", options_sorties)
                col_s1, col_s2 = st.columns(2)
                with col_s1:
                    note_rpe = st.slider("Note d'effort perçu (RPE 1-10)", 1, 10, 5)
                with col_s2:
                    ressenti = st.selectbox("Sensations musculaires", ["Aérien / Top", "Normal", "Jambes lourdes", "Douleurs / Courbatures"])
                
                if st.form_submit_button("Enregistrer ma sensation"):
                    date_choisie = sortie_choisie.split(" - ")[0]
                    # Remplacement de l'ancienne note si elle existe
                    df_rpe_clean = df_rpe[df_rpe["Date"] != date_choisie]
                    df_rpe_nouvelle = pd.DataFrame({"Date": [date_choisie], "RPE": [note_rpe], "Ressenti": [ressenti]})
                    df_rpe_final = pd.concat([df_rpe_clean, df_rpe_nouvelle], ignore_index=True)
                    df_rpe_final.to_csv(FICHIER_RPE, index=False)
                    st.success("✅ Enregistré avec succès !")
                    st.rerun()

# ----------------------------------
# PAGE 2 : ÉVOLUTION ET FORME
# ----------------------------------
elif menu == "📈 Évolution":
    st.title("📈 Évolution & Forme")
    
    if st.session_state.garmin_client is None:
        st.info("⚠️ Synchronise ton compte Garmin sur l'onglet Accueil.")
    else:
        # Les indicateurs Garmin (VO2 & Prédictions)
        with st.spinner("Analyse des métriques physiologiques..."):
            try:
                aujourd_hui = pd.Timestamp.now().strftime("%Y-%m-%d")
                predictions = st.session_state.garmin_client.get_race_predictions()
                data_pred = predictions[0] if (isinstance(predictions, list) and len(predictions)>0) else (predictions if isinstance(predictions, dict) else {})
                
                max_metrics = st.session_state.garmin_client.get_max_metrics(aujourd_hui)
                data_vo2 = max_metrics[0] if (isinstance(max_metrics, list) and len(max_metrics)>0) else (max_metrics if isinstance(max_metrics, dict) else {})

                vo2_val = data_vo2.get("vo2MaxPreciseValue") or data_vo2.get("vo2MaxValue") or data_pred.get("vo2Max")
                vo2max_texte = str(round(float(vo2_val), 1)) if vo2_val else "--"

                def formater_temps(sec):
                    if not sec: return "--:--"
                    return f"{int(sec//3600)}h {int((sec%3600)//60):02d}m {int(sec%60):02d}s" if sec >= 3600 else f"{int((sec%3600)//60)}m {int(sec%60):02d}s"

                st.subheader("🔥 Condition Physique (Garmin)")
                col1, col2, col3, col4, col5 = st.columns(5)
                col1.metric("VO2 Max 🫁", vo2max_texte)
                col2.metric("🎯 5 km", formater_temps(data_pred.get("time5K")))
                col3.metric("🎯 10 km", formater_temps(data_pred.get("time10K")))
                col4.metric("🎯 Semi", formater_temps(data_pred.get("timeHalfMarathon")))
                col5.metric("🎯 Marathon", formater_temps(data_pred.get("timeMarathon")))
            except:
                pass # L'application ne plante pas si Garmin refuse de livrer les données

        if not st.session_state.df_sorties.empty:
            st.write("---")
            
            # Croisement Fatigue RPE Humain / Cardio Machine
            st.subheader("🧠 Suivi de la fatigue globale")
            df_fatigue = pd.merge(st.session_state.df_sorties, df_rpe, on="Date", how="inner")
            if not df_fatigue.empty:
                df_fatigue = df_fatigue.sort_values(by="Date").set_index("Date")
                col_f1, col_f2 = st.columns(2)
                with col_f1:
                    st.write("**Effort Perçu (RPE 1-10)**")
                    st.line_chart(df_fatigue["RPE"], color="#39FF14") # Vert fluo sportif
                with col_f2:
                    st.write("**Fréquence Cardiaque (BPM)**")
                    st.line_chart(df_fatigue["FC Moyenne"], color="#FF4B4B") # Rouge
            else:
                st.info("Note ta première sortie dans l'Accueil pour débloquer ton profil de fatigue !")

            st.write("---")
            
            # Graphiques de volume hebdomadaire
            st.subheader("📊 Charge Hebdomadaire")
            df_prog = st.session_state.df_sorties.copy()
            df_prog["Date"] = pd.to_datetime(df_prog["Date"])
            df_prog["Semaine"] = df_prog["Date"].dt.strftime("%Y - S%V")
            df_hebdo = df_prog.groupby("Semaine").agg({"Distance (km)": "sum", "Durée (min)": "sum"}).reset_index().sort_values(by="Semaine")
            
            col_c1, col_c2 = st.columns(2)
            with col_c1:
                st.bar_chart(df_hebdo, x="Semaine", y="Distance (km)")
            with col_c2:
                st.bar_chart(df_hebdo, x="Semaine", y="Durée (min)")

# ----------------------------------
# PAGE 3 : AJOUTER AU PLANNING
# ----------------------------------
elif menu == "➕ Planifier":
    st.title("➕ Programmation")
    choix = st.radio("Sélecteur de type :", ["🏃‍♂️ Entraînement", "🏆 Compétition"], horizontal=True)
    
    if choix == "🏃‍♂️ Entraînement":
        with st.form("form_entrainement", clear_on_submit=True):
            col1, col2 = st.columns(2)
            with col1:
                date_prevue = st.date_input("Date")
                type_course = st.selectbox("Type de séance", ["Footing", "Fractionné", "Sortie Longue", "Récupération"])
            with col2:
                distance_prevue = st.number_input("Distance visée (km)", min_value=0.0, step=0.5)
                objectif_temps = st.number_input("Objectif (minutes)", min_value=0, step=5)
                
            if st.form_submit_button("Ajouter au plan"):
                nouveau = pd.DataFrame({"Date": [date_prevue.strftime("%Y-%m-%d")], "Titre": ["-"], "Type": [type_course], "Terrain": ["-"], "Distance (km)": [distance_prevue], "D+ (m)": ["-"], "Objectif (min)": [objectif_temps]})
                df_planning = pd.concat([df_planning, nouveau], ignore_index=True)
                df_planning.to_csv(FICHIER_CSV, index=False)
                st.success("✅ Séance programmée !")

    elif choix == "🏆 Compétition":
        terrain = st.selectbox("Terrain :", ["Route", "Trail"])
        with st.form("form_course", clear_on_submit=True):
            titre_course = st.text_input("Nom de l'épreuve")
            col1, col2 = st.columns(2)
            with col1:
                date_prevue = st.date_input("Date")
                distance_prevue = st.number_input("Distance (km)", min_value=0.0, step=0.5)
            with col2:
                objectif_temps = st.number_input("Objectif (minutes)", min_value=0, step=5)
                denivele = st.number_input("Dénivelé D+ (m)", min_value=0, step=50) if terrain == "Trail" else "-"
                
            if st.form_submit_button("Ajouter l'objectif"):
                if titre_course == "":
                    st.error("⚠️ Le nom de la course est obligatoire.")
                else:
                    nouveau = pd.DataFrame({"Date": [date_prevue.strftime("%Y-%m-%d")], "Titre": [titre_course], "Type": ["Compétition"], "Terrain": [terrain], "Distance (km)": [distance_prevue], "D+ (m)": [denivele], "Objectif (min)": [objectif_temps]})
                    df_planning = pd.concat([df_planning, nouveau], ignore_index=True)
                    df_planning.to_csv(FICHIER_CSV, index=False)
                    st.success("✅ Objectif verrouillé !")

# ----------------------------------
# PAGE 4 : CALENDRIER GLOBAL
# ----------------------------------
elif menu == "📋 Planning":
    st.title("📋 Mon Calendrier")
    if not df_planning.empty:
        evenements = []
        for _, row in df_planning.iterrows():
            titre = f"🏆 {row['Titre']}" if row["Type"] == "Compétition" else f"🏃‍♂️ {row['Type']}"
            couleur = "#FF4B4B" if row["Type"] == "Compétition" else "#39FF14"
            evenements.append({"title": titre, "start": row["Date"], "end": row["Date"], "color": couleur})
        
        calendar(events=evenements, options={
            "headerToolbar": {"left": "prev,next", "center": "title", "right": "dayGridMonth,timeGridWeek"}, 
            "initialView": "dayGridMonth", 
            "locale": "fr",
            "height": 500
        })
        
        st.write("---")
        st.subheader("Détail des séances prévues")
        st.dataframe(df_planning, use_container_width=True)
    else:
        st.info("Ton calendrier est vide.")
# ----------------------------------
# PAGE 5 : INSPIRATIONS TRAIL & UTMB
# ----------------------------------
elif menu == "🏔️ Inspirations Trail":
    st.title("🏔️ Inspirations & Objectifs")
    
    # Création de deux sous-onglets dans la page
    tab_local, tab_utmb = st.tabs(["🌲 Trails Locaux (Isère)", "🌍 Circuit UTMB (Europe)"])
    
    import random
    aujourd_hui = pd.Timestamp.now().normalize()
    annee_actuelle = aujourd_hui.year
    semaine_actuelle = aujourd_hui.isocalendar().week

    # ==========================================
    # ONGLET 1 : TRAILS LOCAUX
    # ==========================================
    with tab_local:
        st.info("Sélection de la semaine ! Voici 3 courses mythiques autour de Grenoble.")
        
        trails_bdd = [
            {"Nom": "Ultra Trail du Vercors (UTV)", "Lieu": "Méaudre", "Distances": "85km, 42km", "Dist_defaut": 42, "Mois": 9, "Mois_txt": "Septembre"},
            {"Nom": "Trail de la Fleur du Roy", "Lieu": "Corrençon", "Distances": "14km, 24km", "Dist_defaut": 14, "Mois": 5, "Mois_txt": "Mai"},
            {"Nom": "Trail des Murailles", "Lieu": "Saint-Martin", "Distances": "22km", "Dist_defaut": 22, "Mois": 5, "Mois_txt": "Mai"},
            {"Nom": "Course de la Résistance", "Lieu": "Massif du Vercors", "Distances": "8km, 30km", "Dist_defaut": 30, "Mois": 5, "Mois_txt": "Mai"},
            {"Nom": "Trail du Grand Duc", "Lieu": "Massif de la Chartreuse", "Distances": "70km, 39km, 27km", "Dist_defaut": 39, "Mois": 6, "Mois_txt": "Juin"},
            {"Nom": "Trail des 3 Couvents", "Lieu": "St-Laurent-du-Pont", "Distances": "13km, 24km, 50km", "Dist_defaut": 24, "Mois": 5, "Mois_txt": "Mai"},
            {"Nom": "Passerelles du Monteynard", "Lieu": "Treffort (Trièves)", "Distances": "16km, 27km, 40km, 65km", "Dist_defaut": 27, "Mois": 7, "Mois_txt": "Juillet"},
            {"Nom": "Taillefer Trail Fest", "Lieu": "La Morte (Taillefer)", "Distances": "21km, 50km", "Dist_defaut": 21, "Mois": 7, "Mois_txt": "Juillet"},
            {"Nom": "L'Échappée Belle", "Lieu": "Traversée de Belledonne", "Distances": "40km, 85km, 149km", "Dist_defaut": 40, "Mois": 8, "Mois_txt": "Août"},
            {"Nom": "Ut4M", "Lieu": "Grenoble (4 Massifs)", "Distances": "20km, 40km, 100km, 160km", "Dist_defaut": 40, "Mois": 7, "Mois_txt": "Juillet"},
            {"Nom": "Trail Grenoble Vizille", "Lieu": "Grenoble / Vizille", "Distances": "20km, 30km", "Dist_defaut": 20, "Mois": 4, "Mois_txt": "Avril"},
            {"Nom": "Uriage Trail Belledonne", "Lieu": "Uriage-les-Bains", "Distances": "12km, 23km, 42km", "Dist_defaut": 23, "Mois": 9, "Mois_txt": "Septembre"}
        ]
        
        random.seed(f"{annee_actuelle}-{semaine_actuelle}")
        selection_locale = random.sample(trails_bdd, 3)
        
        for i, course in enumerate(selection_locale):
            mois_course = course["Mois"]
            annee_course = annee_actuelle if mois_course >= aujourd_hui.month else annee_actuelle + 1
            date_approx = pd.Timestamp(year=annee_course, month=mois_course, day=15)
            
            with st.container():
                st.subheader(f"🌲 {course['Nom']}")
                col1, col2 = st.columns([2, 1])
                with col1:
                    st.write(f"📍 **Lieu :** {course['Lieu']} | 📏 **Formats :** {course['Distances']}")
                with col2:
                    st.metric(label="Période", value=f"Mi-{course['Mois_txt']} {annee_course}", delta=f"Dans ~{(date_approx - aujourd_hui).days} jours", delta_color="off")
                
                if st.button(f"➕ Pré-planifier ({course['Dist_defaut']}km)", key=f"btn_loc_{i}"):
                    nouveau = pd.DataFrame({"Date": [date_approx.strftime("%Y-%m-%d")], "Titre": [course['Nom']], "Type": ["Compétition"], "Terrain": ["Trail"], "Distance (km)": [course['Dist_defaut']], "D+ (m)": ["-"], "Objectif (min)": [0]})
                    df_planning = pd.concat([df_planning, nouveau], ignore_index=True)
                    df_planning.to_csv(FICHIER_CSV, index=False)
                    st.success(f"✅ Objectif ajouté !")
            st.write("---")

    # ==========================================
    # ONGLET 2 : CIRCUIT UTMB WORLD SERIES
    # ==========================================
    with tab_utmb:
        st.info("Objectif Running Stones 💎 ! Les événements officiels by UTMB en France, Suisse, Italie et Espagne pour accéder aux finales de Chamonix.")
        
        utmb_bdd = [
            # FRANCE
            {"Nom": "Trail Alsace Grand Est", "Pays": "🇫🇷 France", "Lieu": "Obernai", "Mois": 5, "Mois_txt": "Mai", "Statut": "🟢 Inscriptions ouvertes", "Distances": "34km, 50km, 100km, 100M", "Dist_defaut": 50},
            {"Nom": "Trail du Saint-Jacques", "Pays": "🇫🇷 France", "Lieu": "Le Puy-en-Velay", "Mois": 6, "Mois_txt": "Juin", "Statut": "🟢 Inscriptions ouvertes", "Distances": "20km, 50km, 80km, 100km", "Dist_defaut": 50},
            {"Nom": "Restonica Trail", "Pays": "🇫🇷 France", "Lieu": "Corse", "Mois": 7, "Mois_txt": "Juillet", "Statut": "🟢 Inscriptions ouvertes", "Distances": "33km, 69km, 110km", "Dist_defaut": 69},
            {"Nom": "Nice Côte d'Azur", "Pays": "🇫🇷 France", "Lieu": "Nice", "Mois": 9, "Mois_txt": "Septembre", "Statut": "🟠 Ouverture des inscriptions : Décembre", "Distances": "20km, 50km, 100km, 100M", "Dist_defaut": 50},
            {"Nom": "Ultra-Trail du Mont Ventoux", "Pays": "🇫🇷 France", "Lieu": "Malaucène", "Mois": 4, "Mois_txt": "Avril", "Statut": "🔴 Inscriptions généralement complètes vite", "Distances": "20km, 50km, 100km", "Dist_defaut": 50},
            # SUISSE
            {"Nom": "Trail Verbier St-Bernard", "Pays": "🇨🇭 Suisse", "Lieu": "Verbier", "Mois": 7, "Mois_txt": "Juillet", "Statut": "🟢 Inscriptions ouvertes", "Distances": "26km, 42km, 76km, 140km", "Dist_defaut": 42},
            {"Nom": "Eiger Ultra-Trail", "Pays": "🇨🇭 Suisse", "Lieu": "Grindelwald", "Mois": 7, "Mois_txt": "Juillet", "Statut": "🟢 Inscriptions ouvertes (très demandé)", "Distances": "16km, 35km, 51km, 101km", "Dist_defaut": 51},
            {"Nom": "Wildstrubel", "Pays": "🇨🇭 Suisse", "Lieu": "Crans-Montana", "Mois": 9, "Mois_txt": "Septembre", "Statut": "🟢 Inscriptions ouvertes", "Distances": "25km, 50km, 70km, 113km", "Dist_defaut": 50},
            # ITALIE
            {"Nom": "Chianti Ultra Trail", "Pays": "🇮🇹 Italie", "Lieu": "Toscane", "Mois": 3, "Mois_txt": "Mars", "Statut": "🟢 Inscriptions ouvertes", "Distances": "20km, 42km, 73km, 100km", "Dist_defaut": 42},
            {"Nom": "La Sportiva Lavaredo", "Pays": "🇮🇹 Italie", "Lieu": "Dolomites", "Mois": 6, "Mois_txt": "Juin", "Statut": "🟡 Sur tirage au sort / Inscriptions ouvertes", "Distances": "20km, 50km, 80km, 120km", "Dist_defaut": 50},
            {"Nom": "Monte Rosa Epic Trail", "Pays": "🇮🇹 Italie", "Lieu": "Vallée d'Aoste", "Mois": 7, "Mois_txt": "Juillet", "Statut": "🟢 Inscriptions ouvertes", "Distances": "15km, 50km, 100km", "Dist_defaut": 50},
            # ESPAGNE
            {"Nom": "Val d'Aran (Major)", "Pays": "🇪🇸 Espagne", "Lieu": "Pyrénées", "Mois": 7, "Mois_txt": "Juillet", "Statut": "🟢 Ouvert (MAJOR = x2 Running Stones !)", "Distances": "15km, 30km, 55km, 110km, 163km", "Dist_defaut": 55},
            {"Nom": "Tenerife Bluetrail", "Pays": "🇪🇸 Espagne", "Lieu": "Canaries", "Mois": 4, "Mois_txt": "Avril", "Statut": "🟢 Inscriptions ouvertes", "Distances": "24km, 47km, 73km, 110km", "Dist_defaut": 47},
            {"Nom": "Mallorca by UTMB", "Pays": "🇪🇸 Espagne", "Lieu": "Majorque", "Mois": 11, "Mois_txt": "Novembre", "Statut": "🟠 Ouverture des inscriptions : Printemps", "Distances": "26km, 42km, 69km, 140km", "Dist_defaut": 69}
        ]
        
        # On affiche la liste complète sans tirage au sort, groupée pour que ce soit clair
        for i, course in enumerate(utmb_bdd):
            mois_course = course["Mois"]
            annee_course = annee_actuelle if mois_course >= aujourd_hui.month else annee_actuelle + 1
            date_approx = pd.Timestamp(year=annee_course, month=mois_course, day=15)
            
            with st.container():
                st.subheader(f"{course['Pays']} - {course['Nom']}")
                col1, col2 = st.columns([2, 1])
                with col1:
                    st.write(f"📍 **Lieu :** {course['Lieu']}")
                    st.write(f"📏 **Formats :** {course['Distances']}")
                    st.write(f"📝 **Statut :** {course['Statut']}")
                with col2:
                    st.metric(label="Prochaine édition", value=f"{course['Mois_txt']} {annee_course}")
                
                if st.button(f"💎 Planifier mon objectif UTMB ({course['Dist_defaut']}km)", key=f"btn_utmb_{i}"):
                    nouveau = pd.DataFrame({"Date": [date_approx.strftime("%Y-%m-%d")], "Titre": [course['Nom']], "Type": ["Compétition"], "Terrain": ["Trail"], "Distance (km)": [course['Dist_defaut']], "D+ (m)": ["-"], "Objectif (min)": [0]})
                    df_planning = pd.concat([df_planning, nouveau], ignore_index=True)
                    df_planning.to_csv(FICHIER_CSV, index=False)
                    st.success(f"✅ Objectif UTMB ajouté au calendrier !")
            st.write("---")