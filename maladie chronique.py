import streamlit as st
import pandas as pd  # C'est cette ligne qui définit 'pd' !
import os
import openai
from datetime import datetime

# --- SAISIE DYNAMIQUE (BARRE LATÉRALE) ---
st.sidebar.header("📋 Paramètres du Patient")

# Ces variables deviennent dynamiques : si tu changes le chiffre, tout le code s'adapte
age_patient = st.sidebar.number_input("Âge du patient", value=27, step=1)
poids = st.sidebar.number_input("Poids (kg)", value=65.0, step=0.1)
taille = st.sidebar.number_input("Taille (m)", value=1.79, step=0.01)
sexe = st.sidebar.radio("Sexe", ["Homme", "Femme"], horizontal=True)
fumeur = st.sidebar.toggle("Tabagisme actif", value=True)

# ==========================================
# SECTION 1 : CALCULS DYNAMIQUES
# ==========================================
# Calcul de l'IMC
if taille > 0:
    imc_dynamique = poids / (taille**2)
else:
    imc_dynamique = 0

# Calcul de la Clairance (Cockcroft-Gault)
# k est défini selon le sexe choisi dans ta sidebar
k_coeff = 1.23 if sexe == "Homme" else 1.04
creat_val = st.sidebar.number_input("Créatininémie (mg/L)", value=10.0, step=0.1)

if creat_val > 0:
    clairance_dynamique = ((140 - age_patient) * poids * k_coeff) / creat_val
else:
    clairance_dynamique = 0

# ==========================================
# SECTION 2 : AFFICHAGE EN COLONNES
# ==========================================
st.divider()
st.subheader("📊 Scores Biométriques en Temps Réel")

# Création des deux colonnes
col_imc, col_renal = st.columns(2)

with col_imc:
    st.metric("IMC Actuel", f"{imc_dynamique:.1f} kg/m²")
    if imc_dynamique >= 25:
        st.warning("Surpoids")
    elif imc_dynamique < 18.5:
        st.info("Sous-poids")
    else:
        st.success("Poids Idéal")

with col_renal:
    st.metric("Clairance Estimée", f"{clairance_dynamique:.1f} ml/min")
    if clairance_dynamique < 60:
        st.error("Alerte : Fonction rénale diminuée")
    else:
        st.success("Fonction rénale normale")

# ==========================================
# SECTION 3 : PRÉPARATION DU DOSSIER POUR L'IA
# ==========================================
# Cette variable sera utilisée par ton bouton IA plus bas
dossier_clinique = f"""
Patient de {age_patient} ans, {sexe}.
Poids: {poids}kg, Taille: {taille}m.
IMC: {imc_dynamique:.1f}.
Tabagisme: {'Oui' if fumeur else 'Non'}.
Clairance: {clairance_dynamique:.1f} ml/min.
"""
# Fonction pour gérer la base de données locale
def enregistrer_dans_csv(donnees):
    chemin_fichier = os.path.expanduser("~/Desktop/registre_medical.csv")
    
    # Transformer les données en tableau (DataFrame)
    df_nouveau = pd.DataFrame([donnees])
    
    # Si le fichier n'existe pas, on le crée avec les colonnes
    if not os.path.exists(chemin_fichier):
        df_nouveau.to_csv(chemin_fichier, index=False)
    else:
        # S'il existe, on ajoute la ligne à la fin
        df_nouveau.to_csv(chemin_fichier, mode='a', header=False, index=False)
    
    return chemin_fichier
# --- SAISIE DES DONNÉES CLINIQUES ---
with st.sidebar:
    st.header("📋 Constantes & Biologie")
    age_debut = st.number_input("Âge au diagnostic", value=27) # Ton âge actuel pour test
    imc = st.number_input("IMC (kg/m²)", value=20.4) # Calculé selon ton profil (65kg/1.79m)
    glycemie_aj = st.number_input("Glycémie à jeun (g/L)", value=1.10, format="%.2f")
    hba1c = st.slider("HbA1c (%)", 4.0, 15.0, 6.5)
    peptides_c = st.selectbox("Peptide C (si disponible)", ["Non fait", "Bas/Effondré", "Normal/Elevé"])
    cetose = st.checkbox("Présence de cétonurie / Signes d'insulinopénie")

# --- LOGIQUE DE DIFFÉRENCIATION ---
st.header("🔍 Analyse du Diabète")

if glycemie_aj >= 1.26 or hba1c >= 6.5:
    # Détermination du Type
    if age_debut < 30 and imc < 25 and (peptides_c == "Bas/Effondré" or cetose):
        type_diabete = "Type 1 (Insulinodépendant)"
        couleur = "red"
    else:
        type_diabete = "Type 2 (Insulinorésistant)"
        couleur = "orange"
    
    st.subheader(f"Diagnostic probable : Diabète {type_diabete}")
    
    # --- DÉVELOPPEMENT PAR TYPE ---
    tabs = st.tabs(["Facteurs de Risque", "Bilans", "Traitement", "Surveillance"])
    
    with tabs[0]: # Facteurs de Risque
        if "Type 1" in type_diabete:
            st.write("* Terrain génétique (HLA), Auto-immunité, Antécédents familiaux de maladies auto-immunes.")
        else:
            st.write("* Sédentarité, Alimentation, Surpoids, Hérédité, Tabagisme.")
            if imc > 25: st.warning("Facteur aggravant : Surpoids.")

    with tabs[1]: # Bilans
        st.write("**Bilan initial :** Bilan rénal (Créat, albuminurie), Fond d'œil, Bilan lipidique, ECG.")
        if "Type 1" in type_diabete: st.write("**Spécifique T1 :** Anticorps anti-GAD, anti-IA2, anti-ZNT8.")

    with tabs[2]: # Traitement
        if "Type 1" in type_diabete:
            st.info("**Schéma Insulinique :** Basal-Bolus indispensable.")
        else:
            st.info("**Échelons :** 1. RHD | 2. Metformine | 3. iSGLT2 ou GLP1-RA (selon risque CV).")

    with tabs[3]: # Surveillance
        st.write("* HbA1c tous les 3 mois (Objectif < 7% en général).")
        st.write("* Examen des pieds annuel, Microalbuminurie annuelle.")

else:
    st.success("Les critères actuels ne remplissent pas le diagnostic de diabète.")

# --- SECTION HTA ---
st.divider()
st.header("🫀 Évaluation HTA")
pas = st.slider("Pression Systolique (mmHg)", 90, 200, 120)
pad = st.slider("Pression Diastolique (mmHg)", 60, 120, 80)


if pas >= 140 or pad >= 90:
    st.error(f"HTA confirmée : {pas}/{pad} mmHg")
    st.write("**Conduite à tenir :** MAPA/AUTOTENSION pour confirmer, recherche de retentissement (HVG, rein).")
else:
    st.success("Tension artérielle contrôlée.")
    # --- DANS LAbr SECTION TRAITEMENT (TABS[2]) ---
    with tabs[2]: 
        st.subheader("💊 Proposition d'Ordonnance Type")
        
        if "Type 1" in type_diabete:
            ordonnance = """
            1. Insulinothérapie Basal-Bolus :
               - Insuline Glargine (ex: Lantus) : XX unités au coucher.
               - Insuline Rapide (ex: Novorapid) : XX unités avant chaque repas (selon glycémie et glucides).
            2. Autosurveillance glycémique : 4 à 6 fois par jour.
            3. Éducation thérapeutique : Gestion des hypoglycémies.
            """
        else:
            ordonnance = """
            1. Règles Hygiéno-Diététiques (RHD) : Activité physique 150 min/semaine.
            2. Metformine 500 mg : 1 cp x 2 par jour au milieu des repas (titration progressive).
            3. Si objectif non atteint : iSGLT2 ou GLP1-RA (protection cardio-rénale).
            """
        
        # Affichage de l'ordonnance dans un bloc propre
        st.code(ordonnance, language="text")
        
        # Ajout systématique pour l'HTA si confirmée
        if pas >= 140 or pad >= 90:
            st.warning("**Ajout HTA :** Envisager IEC ou ARA II (ex: Périndopril ou Valsartan) pour néphroprotection.")
            # ==========================================
# MODULE LIPIDIQUE (FRIEDEWALD)
# ==========================================
st.sidebar.markdown("---")
st.sidebar.header("🧪 Bilan Lipidique (g/L)")

cho_total = st.sidebar.number_input("Cholestérol Total", value=2.00, step=0.01)
hdl = st.sidebar.number_input("HDL (Bon cholestérol)", value=0.50, step=0.01)
tri = st.sidebar.number_input("Triglycérides", value=1.50, step=0.01)

# Calcul du LDL (Formule de Friedewald : LDL = CT - HDL - TG/5)
# Note : Cette formule n'est valable que si les TG < 4 g/L
if tri < 4.0:
    ldl_calc = cho_total - hdl - (tri / 5)
else:
    ldl_calc = 0 # Nécessite un dosage direct si TG trop élevés

non_hdl = cho_total - hdl
# ==========================================
# MODULE SCORE2 (RISQUE CARDIOVASCULAIRE)
# ==========================================
st.divider()
st.subheader("📊 Évaluation SCORE2 (Risque à 10 ans)")

# Note : Le vrai calcul SCORE2 utilise des constantes complexes selon l'âge et la zone géographique.
# Voici une version simplifiée pour structurer ton interface :

def estimer_score2(age, tabac, pression, nhdl, sexe_patient):
    # Logique simplifiée : Le risque augmente avec l'âge, la pression, le tabac et le cholestérol
    base_risk = 0.5
    if tabac: base_risk += 3.0
    if pression > 140: base_risk += 2.5
    if nhdl > 1.6: base_risk += 1.5
    if age > 50: base_risk += 4.0
    return base_risk

risque_estime = estimer_score2(age_patient, fumeur, pas, non_hdl, sexe)

# Affichage visuel du risque
col_s1, col_s2 = st.columns([1, 2])

with col_s1:
    if risque_estime < 2.5:
        st.success(f"Risque : {risque_estime}% (Faible)")
        color = "green"
    elif risque_estime < 7.5:
        st.warning(f"Risque : {risque_estime}% (Modéré)")
        color = "orange"
    else:
        st.error(f"Risque : {risque_estime}% (Élevé)")
        color = "red"

with col_s2:
    st.progress(min(risque_estime / 15.0, 1.0))
    st.write("Cibles recommandées : LDL < 0.70 g/L si risque élevé.")

# Affichage des résultats
st.divider()
st.subheader("🧬 Profil Lipidique")

col_l1, col_l2, col_l3 = st.columns(3)

with col_l1:
    st.metric("LDL (Calculé)", f"{ldl_calc:.2f} g/L")
    # Cible simplifiée selon le risque (à affiner avec l'IA plus tard)
    if ldl_calc > 1.00:
        st.warning("Au-dessus de la cible")
    else:
        st.success("Cible atteinte")

with col_l2:
    st.metric("Non-HDL", f"{non_hdl:.2f} g/L")

with col_l3:
    ratio_cho_hdl = cho_total / hdl if hdl > 0 else 0
    st.metric("Ratio CT/HDL", f"{ratio_cho_hdl:.1f}")
            # --- SECTION SURVEILLANCE & OBJECTIFS ---
st.divider()
st.header("📈 Surveillance & Objectifs Thérapeutiques")

# Calcul automatique de l'IMC pour le suivi
imc_actuel = poids / (taille**2)
st.write(f"**IMC actuel :** {imc_actuel:.1f} kg/m²")

col_obj1, col_obj2 = st.columns(2)

with col_obj1:
    st.subheader("Objectifs Diabète")
    cible_hba1c = 7.0 if age_debut > 40 else 6.5
    if hba1c <= cible_hba1c:
        st.success(f"HbA1c conforme (Cible < {cible_hba1c}%)")
    else:
        st.error(f"HbA1c hors cible (Cible < {cible_hba1c}%) - Ajuster le traitement")

with col_obj2:
    st.subheader("Objectifs HTA")
    # Cibles ESC pour un patient jeune (< 65 ans)
    if pas < 130 and pad < 80:
        st.success("Tension aux objectifs (Cible < 130/80 mmHg)")
    else:
        st.warning("Tension à optimiser (Cible < 130/80 mmHg)")
        # --- SECTION SCORE DE RISQUE & COMPLICATIONS ---
st.divider()
st.header("⚠️ Évaluation du Risque de Complications")

risques = []
st.divider()
st.subheader("🛡️ Évaluation du Risque Cardiovasculaire")

# Simulation d'un score simplifié pour le moment
risque_score = 0
if fumeur: risque_score += 2
if pas >= 140: risque_score += 2
if hba1c >= 7: risque_score += 1

col_r1, col_r2 = st.columns([1, 2])
with col_r1:
    if risque_score <= 1:
        st.success("Risque Faible")
    elif risque_score <= 3:
        st.warning("Risque Modéré")
    else:
        st.error("Risque Élevé")

with col_r2:
    st.info(f"Facteurs identifiés : {'Tabac, ' if fumeur else ''}{'HTA, ' if pas >= 140 else ''}{'Diabète mal contrôlé' if hba1c >= 7 else 'Stable'}")
    st.subheader("💊 Aide à la Prescription (Sécurité)")

if clairance_dynamique < 30:
    st.error("🚫 CONTRE-INDICATION : Arrêt immédiat de la Metformine (Risque d'acidose lactique)")
elif clairance_dynamique < 45:
    st.warning("⚠️ PRÉCAUTION : Réduire la dose de Metformine de 50%")
else:
    st.success("✅ Metformine autorisée à pleine dose")
    
# Analyse du Tabagisme (donnée de ton profil personnel)
if fumeur:
    risques.append("🔴 **Risque Cardiovasculaire élevé** : Le tabagisme potentialise l'HTA et le diabète. (Sevrage recommandé).")

# Analyse de l'HTA
if pas >= 140 or pad >= 90:
    risques.append("🟠 **Risque de Néphropathie** : HTA non contrôlée. Urgence : Dosage microalbuminurie/24h.")
    risques.append("🟠 **Risque d'HVG** : Envisager une Échographie Cardiaque.")

# Analyse du Diabète
if hba1c > 8.0:
    risques.append("🔴 **Risque de Rétinopathie** : Déséquilibre glycémique majeur. Urgence : Fond d'œil.")
elif hba1c > 7.0:
    risques.append("🟡 **Risque de Neuropathie** : Surveillance annuelle des pieds au monofilament.")

# Affichage des alertes
if risques:
    for r in risques:
        st.write(r)
else:
    st.success("✅ Profil à faible risque de complications immédiates.")
    # --- CLASSIFICATION HTA ---
st.subheader("📌 Classification de l'HTA")

if pas >= 180 or pad >= 110:
    grade = "Grade 3 (Sévère)"
    conseil = "🚨 URGENCE : Avis spécialisé ou hospitalisation si signes d'appel."
elif pas >= 160 or pad >= 100:
    grade = "Grade 2 (Modérée)"
    conseil = "💊 Initiation thérapeutique immédiate recommandée."
elif pas >= 140 or pad >= 90:
    grade = "Grade 1 (Légère)"
    conseil = "🥗 RHD pendant 3-6 mois, puis traitement si risque CV élevé."
else:
    grade = "Optimale / Normale"
    conseil = "✅ Surveillance annuelle."

st.info(f"**Diagnostic :** {grade}")
st.write(f"**Conduite à tenir :** {conseil}")
# --- CALCUL DU RISQUE COMBINÉ ---
st.divider()
st.header("🛡️ Évaluation du Risque Global")

score_risque = 0

# Facteurs aggravants (Basés sur ton profil)
if fumeur: score_risque += 2
if imc > 25: score_risque += 1
if pas >= 140: score_risque += 2
if hba1c > 7: score_risque += 2

# Interprétation
if score_risque >= 5:
    st.error("🔥 RISQUE TRÈS ÉLEVÉ : Nécessite une prise en charge agressive (Statines + Antihypertenseurs).")
elif score_risque >= 3:
    st.warning("⚠️ RISQUE MODÉRÉ : Surveillance rapprochée des organes cibles (Reins, Yeux).")
else:
    st.success("🟢 RISQUE FAIBLE : Continuer la prévention primaire.")
    # --- SECTION NÉPHROLOGIE ---
st.divider()
st.header("🧪 Fonction Rénale & Néphroprotection")

creatinine = st.number_input("Créatininémie (mg/L)", value=10.0, step=1.0)

sexe = st.radio("Sexe du patient", ["Homme", "Femme"], horizontal=True)

# Calcul de la Clairance (Cockcroft-Gault)
k = 1.23 if sexe == "Homme" else 1.04
clairance = ((140 - age_debut) * poids * k) / creatinine

st.metric("Clairance de la Créatinine (estimée)", f"{clairance:.1f} ml/min")

# Interprétation clinique
if clairance < 30:
    st.error("🚨 Insuffisance Rénale Sévère : ARRÊT de la Metformine requis. Avis néphrologique.")
elif clairance < 60:
    st.warning("⚠️ Insuffisance Rénale Modérée : Réduire les doses de Metformine. Surveillance étroite.")
else:
    st.success("✅ Fonction rénale normale. Poursuite des traitements standards possible.")
    st.divider()
st.header("📂 Archivage & Registre")
with st.expander("🥗 Conseils Personnalisés"):
    if imc_dynamique > 25:
        st.write("- **Nutrition** : Objectif perte de poids de 5 à 10%. Réduction des glucides rapides.")
    if fumeur:
        st.write("- **Tabac** : Information sur les substituts nicotiniques (L'arrêt réduit le risque CV de 50% en 1 an).")
    if pas > 130:
        st.write("- **Sel** : Limitation à < 5g/jour. Augmentation de l'apport en potassium.")
        st.divider()
st.header("📋 Observation Médicale Complète")

# --- MODULE 1 : EXAMEN CLINIQUE SYSTÉMATIQUE ---
with st.expander("🩺 Examen Clinique Détaillé", expanded=False):
    col_cl1, col_cl2 = st.columns(2)
    
    with col_cl1:
        st.subheader("Cardio-Vasculaire")
        fc = st.number_input("Fréquence Cardiaque (bpm)", value=75)
        rythme = st.selectbox("Rythme", ["Régulier", "Irrégulier (AC/FA ?)", "Bradycardie", "Tachycardie"])
        souffle_coeur = st.checkbox("Souffle cardiaque")
        eclat_b2 = st.checkbox("Éclat du B2 (HTA ?)")
        omi = st.checkbox("OMI (Godet +)")
        
        st.subheader("Neurologique & Pieds")
        sensib_pied = st.selectbox("Sensibilité monofilament", ["Normale", "Diminuée", "Abolie"])
        reflexes = st.selectbox("Réflexes ostéotendineux", ["Normaux", "Vifs", "Diminués/Abolis"])
        plaie_pied = st.checkbox("Présence de plaie ou mal perforant")

    with col_cl2:
        st.subheader("Pleuropulmonaire")
        fr = st.number_input("Fréquence Respiratoire", value=16)
        auscultation = st.selectbox("Auscultation", ["Murmure vésiculaire normal", "Râles crépitants (IVG ?)", "Sibilants"])
        
        st.subheader("Autres constantes")
        temp = st.number_input("Température (°C)", value=37.0, step=0.1)
        bu = st.selectbox("Bandelette Urinaire", ["Négative", "Protéinurie", "Glycosurie", "Nitrites+"])

# --- MODULE 2 : TRAITEMENT DÉTAILLÉ ---
with st.expander("💊 Stratégie Thérapeutique Actuelle", expanded=False):
    st.info("Sélectionnez les molécules pour vérifier les interactions et doses.")
    
    # Antidiabétiques
    st.write("**Antidiabétiques :**")
    c1, c2, c3 = st.columns(3)
    metformine = c1.checkbox("Metformine")
    sulfamides = c2.checkbox("Sulfamides (Gliclazide...)")
    dpp4_sglt2 = c3.checkbox("DPP4 / SGLT2i")
    insuline = st.toggle("Patient sous Insuline")
    
    # Antihypertenseurs
    st.write("**Antihypertenseurs :**")
    c4, c5, c6 = st.columns(3)
    iec_ara2 = c4.checkbox("IEC ou ARA II")
    inhib_calcique = c5.checkbox("Inhibiteur Calcique")
    diuretique = c6.checkbox("Diurétique (Thiazidique/Anse)")
    beta_bloquant = st.checkbox("Bêta-bloquant")
    
    # Autres
    st.write("**Autres :**")
    statine = st.checkbox("Statine (Atorvastatine/Rosuvastatine)")
    antiagregant = st.checkbox("Antiagrégant (Aspirine/Clopidogrel)")

nom_patient = st.text_input("Identifiant ou Initiales du Patient", key="input_nom")

if st.button("Sauvegarder la consultation", key="btn_save_csv"):
    if nom_patient:
        # On prépare le dictionnaire de données
       # --- BLOC DE SAUVEGARDE COMPLET ET CORRIGÉ ---
        infos = {
            "Date": pd.Timestamp.now().strftime("%d/%m/%Y"),
            "Patient": nom_patient,
            "Poids": poids,
            "IMC": round(imc_dynamique, 1),
            "Clairance": round(clairance_dynamique, 1),
            "HbA1c": hba1c,
            "Tension": f"{pas}/{pad}",
            "LDL_calc": round(ldl_calc, 2),  # <--- LE VOICI !
            "Examen": f"FC:{fc}, BU:{bu}, Pieds:{sensib_pied}, OMI:{'Oui' if omi else 'Non'}",
            "Traitement": f"{'Insuline ' if insuline else ''}{'IEC/ARA2 ' if iec_ara2 else ''}{'Statine ' if statine else ''}{'Metformine' if metformine else ''}",
            "Score2": f"{risque_estime}%",
            "Tabac": "Oui" if fumeur else "Non"
        }
        
        chemin = enregistrer_dans_csv(infos)
        st.success(f"✅ Consultation enregistrée dans : {chemin}")
    else:
        st.error("Veuillez entrer un identifiant patient.")
        # ==========================================
# SECTION : HISTORIQUE & GRAPHIKES
# ==========================================
st.divider()
st.subheader("📈 Évolution du Patient")

chemin_fichier = os.path.expanduser("~/Desktop/registre_medical.csv")

if os.path.exists(chemin_fichier):
    # Charger les données du registre
    df_historique = pd.read_csv(chemin_fichier)
    
    # Filtrer par le patient actuellement sélectionné pour ne pas mélanger les dossiers
    if nom_patient:
        df_patient = df_historique[df_historique['Patient'] == nom_patient]
        
        if not df_patient.empty:
            # Créer un onglet pour chaque type d'évolution
            tab_hba1c, tab_tension, tab_poids = st.tabs(["HbA1c", "Tension", "Poids"])
            
            with tab_hba1c:
                st.line_chart(df_patient.set_index('Date')['HbA1c'])
                st.info(f"Dernière HbA1c enregistrée : {df_patient['HbA1c'].iloc[-1]}%")

            with tab_tension:
                # On affiche l'évolution de la tension (systolique)
                # Note: nécessite que la tension soit enregistrée en numérique pour le graphique
                st.write("Visualisation des données de santé enregistrées.")
                st.dataframe(df_patient[['Date', 'Tension', 'Clairance']])

            with tab_poids:
                st.area_chart(df_patient.set_index('Date')['Poids'])
                st.write(f"Variation de poids sur {len(df_patient)} consultations.")
        else:
            st.info("Aucun historique trouvé pour ce nom de patient. Enregistrez une consultation pour commencer le suivi.")
    else:
        st.info("Entrez un nom de patient dans la section 'Archivage' pour voir son historique.")
else:
    st.info("Le registre est vide. Le graphique apparaîtra dès votre premier enregistrement.")
import openai  # L'outil pour parler à l'IA

# --- SECTION IA (À COLLER À LA PlACE DE L'ERREUR) ---
try:
    st.divider()
    st.header("🤖 Consultation Assistée par IA")

    api_key = st.text_input("Entrez votre clé API OpenAI", type="password")

    if st.button("Demander une synthèse à l'IA"):
        if not api_key:
            st.error("Veuillez entrer une clé API.")
        else:
            client = openai.OpenAI(api_key=api_key)
            
            instructions_expert = """
            Tu es un assistant expert en maladies métaboliques et cardiovasculaires. 
            Ton rôle est d'aider un médecin de 27 ans dans son raisonnement clinique.
            1. Sources : ADA (Diabète) et ESC (HTA).
            2. Vigilance : Néphroprotection et Clairance.
            3. Profil : Patient de 65kg, 1m79, fumeur.
            """

            dossier_clinique = f"Patient de {age_debut} ans. Poids: {poids}kg. Tension: {pas}/{pad}. HbA1c: {hba1c}%. Tabac: {fumeur}. Clairance: {clairance:.1f} ml/min."

            response = client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": instructions_expert},
                    {"role": "user", "content": f"Analyse ce dossier : {dossier_clinique}"}
                ]
            )
            st.subheader("👨‍⚕️ Avis de l'Expert IA :")
            st.write(response.choices[0].message.content)

except Exception as e:
    st.error(f"Une erreur est survenue : {e}")
        
st.header("🎯 Cibles Thérapeutiques Personnalisées")

col_c1, col_c2, col_c3 = st.columns(3)

with col_c1:
    st.metric("Cible HbA1c", "< 6.5%", f"{hba1c - 6.5:.1f}%", delta_color="inverse")
    
with col_c2:
    st.metric("Cible Tension", "< 130/80", f"{pas - 130}/{pad - 80}", delta_color="inverse")

with col_c3:
    st.metric("Cible IMC", "18.5 - 25", f"{imc_actuel:.1f}")
    from fpdf import FPDF
import base64

def generer_pdf(contenu_ia, infos_patient):
    pdf = FPDF()
    pdf.add_page()
    
    # En-tête
    pdf.set_font("Arial", 'B', 16)
    pdf.cell(200, 10, "RAPPORT MÉDICAL D'AIDE À LA DÉCISION", ln=True, align='C')
    pdf.set_font("Arial", '', 10)
    pdf.cell(200, 10, f"Généré le : {infos_patient['Date']}", ln=True, align='C')
    pdf.ln(10)
    
    # Section Patient
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(0, 10, f"Dossier Patient : {infos_patient['Patient']}", ln=True)
    pdf.set_font("Arial", '', 11)
    pdf.multi_cell(0, 10, f"Biométrie : IMC {infos_patient['IMC']} | Clairance: {infos_patient['Clairance']} ml/min | Score2: {infos_patient['Score2']}")
    pdf.ln(5)
    
    # Section Analyse IA
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(0, 10, "SYNTHÈSE ET RECOMMANDATIONS :", ln=True)
    pdf.set_font("Arial", '', 11)
    # On nettoie le texte pour éviter les erreurs de caractères spéciaux
    texte_ia = contenu_ia.encode('latin-1', 'replace').decode('latin-1')
    pdf.multi_cell(0, 7, texte_ia)
    
    # Pied de page
    pdf.ln(10)
    pdf.set_font("Arial", 'I', 8)
    pdf.cell(0, 10, "Ce document est une aide au raisonnement clinique et ne remplace pas la responsabilité du médecin.", ln=True, align='C')
    
    return pdf.output(dest='S').encode('latin-1')

# --- AFFICHAGE DU BOUTON DANS STREAMLIT ---
if 'response' in locals(): # Vérifie si l'IA a déjà répondu
    pdf_base64 = generer_pdf(response.choices[0].message.content, infos)
    st.download_button(
        label="📄 Télécharger le Rapport PDF",
        data=pdf_base64,
        file_name=f"Rapport_{nom_patient}.pdf",
        mime="application/pdf",
        key="btn_pdf"
    )