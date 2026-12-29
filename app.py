import streamlit as st
import pandas as pd
import datetime
import hashlib
from pdf_generator import crea_pdf_rapporto

# ==========================================
# 1. CONFIGURAZIONE PAGINA & CHIAVE LICENZE
# ==========================================
CHIAVE_SEGRETA_MASTER = "LABPROVE_MULTI_2026_STELLA_KEY_7741"

st.set_page_config(
    page_title="LabProve Pro — Gestione Prove di Laboratorio",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded"
)

def genera_chiave_licenza(email_o_piva: str) -> str:
    base = f"{email_o_piva.strip().upper()}::{CHIAVE_SEGRETA_MASTER}"
    digest = hashlib.sha256(base.encode()).hexdigest().upper()
    return f"LAB-{digest[:4]}-{digest[4:8]}-{digest[8:12]}"

def verifica_chiave_licenza(email_o_piva: str, chiave_inserita: str) -> bool:
    return chiave_inserita.strip().upper() == genera_chiave_licenza(email_o_piva)

# ==========================================
# 2. GESTIONE STATO SESSIONE & PROVA 15 GG
# ==========================================
if "data_primo_accesso" not in st.session_state:
    st.session_state["data_primo_accesso"] = datetime.date.today()
if "licenza_sbloccata" not in st.session_state:
    st.session_state["licenza_sbloccata"] = False
if "utente_licenza" not in st.session_state:
    st.session_state["utente_licenza"] = ""

oggi = datetime.date.today()
giorni_trascorsi = (oggi - st.session_state["data_primo_accesso"]).days
giorni_rimanenti = max(0, 15 - giorni_trascorsi)

# ==========================================
# 3. SIDEBAR: STATO LICENZA & CONTATTO DIRETTO
# ==========================================
with st.sidebar:
    st.title("🔬 LabProve Pro")
    st.caption("Gestione Prove Tecniche Multi-Settore")
    st.markdown("---")

    st.subheader("🔑 Stato Licenza")
    if st.session_state["licenza_sbloccata"]:
        st.success(f"✅ Licenza a Vita Attiva\n({st.session_state['utente_licenza']})")
    else:
        st.warning(f"⏳ Prova Gratuita: **{giorni_rimanenti} giorni** rimasti")
        with st.expander("🔓 Attiva Licenza a Vita", expanded=True):
            st.caption(
                "Per ricevere la chiave di attivazione permanente o richiedere personalizzazioni, "
                "contattami via Email (`unoditrecento@gmail.com`) o WhatsApp (`340/8477157`)."
            )
            email_in = st.text_input("La tua Email / P.IVA:")
            key_in = st.text_input("Chiave di Sblocco (LAB-XXXX-XXXX-XXXX):")
            if st.button("Attiva Licenza", use_container_width=True):
                if email_in and verifica_chiave_licenza(email_in, key_in):
                    st.session_state["licenza_sbloccata"] = True
                    st.session_state["utente_licenza"] = email_in
                    st.rerun()
                else:
                    st.error("Chiave non valida.")

# ==========================================
# 4. INTESTAZIONE, LOGO E ACCETTAZIONE
# ==========================================
st.title("🔬 LabProve Pro — Gestione Prove Tecniche Multi-Settore")
st.markdown("Personalizza l'intestazione con il tuo logo, compila i dati del campione e scarica la **Scheda Tecnica di Prova in PDF**.")

with st.expander("🏢 0. Intestazione & Logo Aziendale (Stampati nel PDF)", expanded=True):
    col_l1, col_l2, col_l3 = st.columns([2, 2, 1.5])
    with col_l1:
        lab_nome = st.text_input("Nome Studio / Laboratorio:", value="Laboratorio Tecnico Alfa S.r.l.")
    with col_l2:
        lab_dettagli = st.text_area(
            "Indirizzo, P.IVA, Contatti:",
            value="Via Esempio 10 - 00100 Citta (PR)\nP.IVA 00000000000 - Tel. 000/000000 - info@esempio.it",
            height=68
        )
    with col_l3:
        logo_file = st.file_uploader("Carica Logo Aziendale (PNG/JPG):", type=["png", "jpg", "jpeg"])
        logo_bytes = logo_file.read() if logo_file else None
        if logo_bytes:
            st.image(logo_bytes, caption="Anteprima Logo", width=110)

with st.expander("📋 1. Dati di Accettazione Campione e Verbale", expanded=True):
    c1, c2, c3 = st.columns(3)
    with c1:
        num_rapporto = st.text_input("N. Scheda / Verbale:", value="SP-2026/001")
        committente = st.text_input("Committente:", value="Impresa Costruzioni Beta S.r.l.")
        campione = st.text_input("Identificazione Campione:", value="N. 3 Provini cubici 150x150x150 mm - Cls C25/30")
    with c2:
        cantiere = st.text_input("Cantiere / Luogo Prelievo:", value="Cantiere Via Verdi 25 - Localita Esempio")
        data_prelievo = st.date_input("Data Prelievo / Accettazione:", value=datetime.date.today() - datetime.timedelta(days=28))
        data_prova = st.date_input("Data Esecuzione Prova:", value=datetime.date.today())
    with c3:
        norma = st.text_input("Norma / Metodo di Prova:", value="UNI EN 12390-3 / NTC 2018")
        strumenti = st.text_input("Strumentazione Impiegata:", value="Pressa oleodinamica 3000 kN - Matr. PR-01")
        col_f1, col_f2 = st.columns(2)
        with col_f1:
            sperimentatore = st.text_input("Tecnico Operatore:", value="Geom. M. Rossi")
        with col_f2:
            direttore = st.text_input("Responsabile:", value="Ing. L. Bianchi")

st.markdown("---")
# ==========================================
# 5. MODULI DI PROVA & CALCOLO AUTOMATICO
# ==========================================
st.subheader("🧪 2. Selezione Modulo di Prova & Calcolo")
modulo = st.radio(
    "Scegli la tipologia di prova da elaborare:",
    [
        "🧱 Edilizia — Compressione Calcestruzzi (Cubetti / Carote)",
        "🌍 Geotecnica & Aggregati — Contenuto d'Acqua e Granulometria",
        "⚙️ Multi-Settore — Scheda Prova Universale Personalizzabile"
    ],
    horizontal=True
)

df_finale = pd.DataFrame()
riepilogo_testo = ""
settore_scelto = ""

# --- MODULO A: CALCESTRUZZI ---
if "Calcestruzzi" in modulo:
    settore_scelto = "Edilizia & Strutture - Prova di Compressione su Calcestruzzo"
    st.info("Inserisci i dati dei provini: l'app calcola automaticamente la resistenza in MPa (N/mm2) e la media del prelievo.")

    df_cls_init = pd.DataFrame([
        {"Provino": "P1", "Lato/Diam. (mm)": 150.0, "Altezza (mm)": 150.0, "Massa (g)": 8120.0, "Carico Rottura (kN)": 685.0},
        {"Provino": "P2", "Lato/Diam. (mm)": 150.0, "Altezza (mm)": 150.0, "Massa (g)": 8090.0, "Carico Rottura (kN)": 702.0},
        {"Provino": "P3", "Lato/Diam. (mm)": 150.0, "Altezza (mm)": 150.0, "Massa (g)": 8150.0, "Carico Rottura (kN)": 691.0},
    ])
    df_edit = st.data_editor(df_cls_init, num_rows="dynamic", use_container_width=True)

    if not df_edit.empty:
        df_calc = df_edit.copy()
        df_calc["Area (mm2)"] = (df_calc["Lato/Diam. (mm)"] ** 2).round(1)
        df_calc["Resistenza (MPa)"] = ((df_calc["Carico Rottura (kN)"] * 1000.0) / df_calc["Area (mm2)"]).round(2)
        media_mpa = df_calc["Resistenza (MPa)"].mean()
        min_mpa = df_calc["Resistenza (MPa)"].min()
        max_mpa = df_calc["Resistenza (MPa)"].max()

        c_m1, c_m2, c_m3 = st.columns(3)
        c_m1.metric("Resistenza Media (Rcm)", f"{media_mpa:.2f} MPa")
        c_m2.metric("Valore Minimo", f"{min_mpa:.2f} MPa")
        c_m3.metric("Valore Massimo", f"{max_mpa:.2f} MPa")

        df_finale = df_calc[["Provino", "Lato/Diam. (mm)", "Altezza (mm)", "Carico Rottura (kN)", "Resistenza (MPa)"]]
        riepilogo_testo = (
            f"ESITO CALCOLO: Resistenza media a compressione Rcm = {media_mpa:.2f} MPa "
            f"(Min: {min_mpa:.2f} MPa - Max: {max_mpa:.2f} MPa)."
        )

# --- MODULO B: GEOTECNICA & AGGREGATI ---
elif "Geotecnica" in modulo:
    settore_scelto = "Geotecnica, Terre e Aggregati - Analisi Fisica / Granulometrica"
    tab_umid, tab_gran = st.tabs(["💧 Contenuto d'Acqua (Umidità Naturale)", "🪨 Analisi Granulometrica per Setacciatura"])

    with tab_umid:
        df_u_init = pd.DataFrame([
            {"Campione": "C1", "Tara (g)": 45.2, "Tara + Umido (g)": 285.6, "Tara + Secco (g)": 248.1},
            {"Campione": "C2", "Tara (g)": 44.8, "Tara + Umido (g)": 290.0, "Tara + Secco (g)": 251.4},
        ])
        df_u_edit = st.data_editor(df_u_init, num_rows="dynamic", use_container_width=True)
        if not df_u_edit.empty:
            df_u_calc = df_u_edit.copy()
            acqua = df_u_calc["Tara + Umido (g)"] - df_u_calc["Tara + Secco (g)"]
            secco = df_u_calc["Tara + Secco (g)"] - df_u_calc["Tara (g)"]
            df_u_calc["Contenuto Acqua w (%)"] = ((acqua / secco) * 100.0).round(2)
            w_media = df_u_calc["Contenuto Acqua w (%)"].mean()
            st.metric("Contenuto d'Acqua Medio (w)", f"{w_media:.2f} %")
            df_finale = df_u_calc[["Campione", "Tara (g)", "Tara + Umido (g)", "Tara + Secco (g)", "Contenuto Acqua w (%)"]]
            riepilogo_testo = f"ESITO PROVA UMIDITA': Contenuto d'acqua naturale medio w = {w_media:.2f} %."

    with tab_gran:
        peso_tot = st.number_input("Peso totale campione secco iniziale (g):", value=1000.0, min_value=1.0)
        df_g_init = pd.DataFrame([
            {"Setaccio (mm)": "31.5", "Trattenuto Parziale (g)": 0.0},
            {"Setaccio (mm)": "16.0", "Trattenuto Parziale (g)": 120.0},
            {"Setaccio (mm)": "8.0", "Trattenuto Parziale (g)": 240.0},
            {"Setaccio (mm)": "4.0", "Trattenuto Parziale (g)": 190.0},
            {"Setaccio (mm)": "2.0", "Trattenuto Parziale (g)": 150.0},
            {"Setaccio (mm)": "0.5", "Trattenuto Parziale (g)": 180.0},
            {"Setaccio (mm)": "0.063", "Trattenuto Parziale (g)": 95.0},
        ])
        df_g_edit = st.data_editor(df_g_init, num_rows="dynamic", use_container_width=True)
        if not df_g_edit.empty:
            df_g_calc = df_g_edit.copy()
            df_g_calc["Trattenuto Cumulato (g)"] = df_g_calc["Trattenuto Parziale (g)"].cumsum()
            df_g_calc["Passante (%)"] = (
                100.0 - (df_g_calc["Trattenuto Cumulato (g)"] / peso_tot * 100.0)
            ).clip(lower=0).round(1)
            st.line_chart(df_g_calc.set_index("Setaccio (mm)")["Passante (%)"])
            df_finale = df_g_calc
            riepilogo_testo = (
                f"ANALISI GRANULOMETRICA: Massa totale iniziale = {peso_tot:.1f} g. "
                f"Passante al setaccio fine = {df_g_calc['Passante (%)'].iloc[-1]:.1f} %."
            )

# --- MODULO C: MULTI-SETTORE UNIVERSALE ---
else:
    settore_scelto = st.text_input(
        "Specifica il Settore / Ambito della Prova:",
        value="Multi-Settore (Meccanica / Ambientale / Impiantistica / Materiali)"
    )
    st.info("Aggiungi o modifica le righe per qualsiasi parametro di misura. Se compili Min e Max ammessi, l'esito viene verificato automaticamente.")

    df_univ_init = pd.DataFrame([
        {"Parametro / Prova": "Carico di snervamento", "Unita": "MPa", "Valore Rilevato": 465.0, "Min Ammesso": 450.0, "Max Ammesso": 600.0},
        {"Parametro / Prova": "Allungamento a rottura", "Unita": "%", "Valore Rilevato": 14.2, "Min Ammesso": 12.0, "Max Ammesso": 30.0},
        {"Parametro / Prova": "Pressione di collaudo", "Unita": "bar", "Valore Rilevato": 10.5, "Min Ammesso": 10.0, "Max Ammesso": 12.0},
    ])
    df_u_ed = st.data_editor(df_univ_init, num_rows="dynamic", use_container_width=True)

    if not df_u_ed.empty:
        df_u_res = df_u_ed.copy()
        esiti = []
        for _, r in df_u_res.iterrows():
            val = r["Valore Rilevato"]
            vmin = r["Min Ammesso"]
            vmax = r["Max Ammesso"]
            if pd.notna(val):
                ok_min = True if pd.isna(vmin) else (val >= vmin)
                ok_max = True if pd.isna(vmax) else (val <= vmax)
                esiti.append("CONFORME" if (ok_min and ok_max) else "NON CONFORME")
            else:
                esiti.append("-")
        df_u_res["Esito"] = esiti
        st.dataframe(df_u_res, use_container_width=True, hide_index=True)
        df_finale = df_u_res
        non_conf = sum(1 for e in esiti if e == "NON CONFORME")
        if non_conf == 0:
            riepilogo_testo = "ESITO GLOBALE: Tutti i parametri rilevati risultano CONFORMI ai limiti di riferimento."
        else:
            riepilogo_testo = f"ESITO GLOBALE: Rilevate n. {non_conf} NON CONFORMITA' rispetto ai limiti di riferimento."

st.markdown("---")

# ==========================================
# 6. NOTE, FOTO & GENERAZIONE PDF FINALE
# ==========================================
st.subheader("📝 3. Osservazioni Tecniche & Allegato Fotografico")
col_n1, col_n2 = st.columns([2, 1])
with col_n1:
    note_tecniche = st.text_area(
        "Osservazioni, condizioni ambientali durante la prova, eventuali anomalie:",
        value="Prove eseguite in condizioni termoigrometriche standard di laboratorio (T = 20 +/- 2 C, UR >= 50%).",
        height=100
    )
with col_n2:
    foto_file = st.file_uploader("Allega Foto Campione / Rottura (opzionale):", type=["jpg", "jpeg", "png"])
    foto_bytes = foto_file.read() if foto_file else None

st.markdown("---")
dati_generali = {
    "lab_nome": lab_nome,
    "lab_dettagli": lab_dettagli,
    "num_rapporto": num_rapporto,
    "committente": committente,
    "cantiere": cantiere,
    "campione": campione,
    "data_prelievo": data_prelievo.strftime("%d/%m/%Y"),
    "data_prova": data_prova.strftime("%d/%m/%Y"),
    "norma": norma,
    "strumenti": strumenti,
    "sperimentatore": sperimentatore,
    "direttore": direttore,
    "settore": settore_scelto,
}

if not df_finale.empty:
    pdf_bytes = crea_pdf_rapporto(dati_generali, df_finale, note_tecniche, riepilogo_testo, logo_bytes, foto_bytes)
    st.download_button(
        label="📄 SCARICA SCHEDA TECNICA / RELAZIONE IN PDF (Con Logo Aziendale)",
        data=pdf_bytes,
        file_name=f"Scheda_Prova_{num_rapporto.replace('/', '_')}.pdf",
        mime="application/pdf",
        type="primary",
        use_container_width=True,
    )
