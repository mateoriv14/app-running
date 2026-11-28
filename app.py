import streamlit as st
import pandas as pd
import os
from streamlit_calendar import calendar  # LE NOUVEL OUTIL !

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
    st.write("Bienvenue sur mon tableau de bord personnel !")
    st.header("📍 Mes dernières sorties")
    st.dataframe(df, use_container_width=True)

elif menu == "📈 Ma Progression":
    st.title("📈 Ma Progression")
    st.subheader("Distance parcourue")
    st.line_chart(df, x="Date", y="Distance (km)")
    st.subheader("Temps de course")
    st.bar_chart(df, x="Date", y="Durée (min)")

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
            nouvelle_ligne = pd.DataFrame({
                "Date": [date_prevue.strftime("%Y-%m-%d")],
                "Titre": ["-"],
                "Type": [type_course],
                "Terrain": ["-"],
                "Distance (km)": [distance_prevue],
                "D+ (m)": ["-"],
                "Objectif (min)": [objectif_temps]
            })
            df_planning = pd.concat([df_planning, nouvelle_ligne], ignore_index=True)
            df_planning.to_csv(FICHIER_CSV, index=False)
            st.success("✅ Entraînement ajouté au planning !")

    elif choix == "🏆 Une course (Compétition)":
        terrain = st.selectbox("Quel type de terrain ?", ["Route", "Trail"])
        
        with st.form("form_course", clear_on_submit=True):
            titre_course = st.text_input("Nom de la course (ex: Marathon de Paris)")
            col1, col2 = st.columns(2)
            with col1:
                date_prevue = st.date_input("Date de la course")
                distance_prevue = st.number_input("Distance (km)", min_value=0.0, step=0.5)
            with col2:
                objectif_temps = st.number_input("Objectif (minutes)", min_value=0, step=5)
                if terrain == "Trail":
                    denivele = st.number_input("Dénivelé positif D+ (m)", min_value=0, step=50)
                else:
                    denivele = "-"
                
            bouton_soumettre = st.form_submit_button("Planifier la course")

        if bouton_soumettre:
            if titre_course == "":
                st.error("⚠️ N'oublie pas de donner un nom à ta course !")
            else:
                nouvelle_ligne = pd.DataFrame({
                    "Date": [date_prevue.strftime("%Y-%m-%d")],
                    "Titre": [titre_course],
                    "Type": ["Compétition"],
                    "Terrain": [terrain],
                    "Distance (km)": [distance_prevue],
                    "D+ (m)": [denivele],
                    "Objectif (min)": [objectif_temps]
                })
                df_planning = pd.concat([df_planning, nouvelle_ligne], ignore_index=True)
                df_planning.to_csv(FICHIER_CSV, index=False)
                st.success("✅ Course ajoutée au planning !")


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