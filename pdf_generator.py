import os
import tempfile
import pandas as pd
from fpdf import FPDF

def _pulisci_testo(testo) -> str:
    """Converte caratteri speciali per compatibilita' con font standard PDF."""
    if testo is None:
        return "-"
    s = str(testo)
    sostituzioni = {
        "€": "EUR",
        "°": " deg",
        "²": "2",
        "³": "3",
        "±": "+/-",
        "≥": ">=",
        "≤": "<=",
        "’": "'",
        "“": '"',
        "”": '"',
        "–": "-",
        "—": "-",
    }
    for k, v in sostituzioni.items():
        s = s.replace(k, v)
    return s.encode("latin-1", "replace").decode("latin-1")

class RapportoPDF(FPDF):
    def __init__(self, lab_nome: str, lab_dettagli: str, logo_bytes=None):
        super().__init__()
        self.lab_nome = lab_nome
        self.lab_dettagli = lab_dettagli
        self.logo_bytes = logo_bytes

    def header(self):
        if self.logo_bytes:
            with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as tmp:
                tmp.write(self.logo_bytes)
                tmp_path = tmp.name
            try:
                self.image(tmp_path, x=10, y=8, w=28)
            except Exception:
                pass
            finally:
                if os.path.exists(tmp_path):
                    os.remove(tmp_path)
            self.set_x(42)
        else:
            self.set_x(10)

        self.set_font("Helvetica", "B", 13)
        self.set_text_color(15, 23, 42)
        self.cell(0, 6, _pulisci_testo(self.lab_nome), ln=True)

        if self.logo_bytes:
            self.set_x(42)
        self.set_font("Helvetica", "", 8.5)
        self.set_text_color(71, 85, 105)
        self.multi_cell(0, 4.5, _pulisci_testo(self.lab_dettagli))
        self.ln(3)
        self.set_draw_color(2, 132, 199)
        self.set_line_width(0.6)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(5)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(100, 116, 139)
        self.cell(
            0,
            10,
            f"Documento generato con LabProve Pro - Pagina {self.page_no()}/{{nb}}",
            align="C",
        )

def crea_pdf_rapporto(
    dati_gen: dict,
    df_risultati: pd.DataFrame,
    note_tecniche: str,
    riepilogo_calcoli: str,
    logo_bytes=None,
    foto_bytes=None,
) -> bytes:
    pdf = RapportoPDF(dati_gen["lab_nome"], dati_gen["lab_dettagli"], logo_bytes)
    pdf.alias_nb_pages()
    pdf.add_page()

    # Titolo Documento
    pdf.set_fill_color(241, 245, 249)
    pdf.set_font("Helvetica", "B", 12)
    pdf.set_text_color(15, 23, 42)
    titolo = f"SCHEDA TECNICA DI PROVA N. {dati_gen['num_rapporto']} DEL {dati_gen['data_prova']}"
    pdf.cell(0, 9, _pulisci_testo(titolo), border=1, ln=True, align="C", fill=True)
    pdf.ln(4)

    # Sezione 1: Dati Accettazione
    pdf.set_font("Helvetica", "B", 10)
    pdf.set_text_color(2, 132, 199)
    pdf.cell(0, 6, "1. DATI DI ACCETTAZIONE E IDENTIFICAZIONE CAMPIONE", ln=True)
    pdf.set_text_color(30, 41, 59)

    righe_info = [
        ("Settore / Tipologia Prova:", dati_gen["settore"]),
        ("Committente:", dati_gen["committente"]),
        ("Cantiere / Luogo Prelievo:", dati_gen["cantiere"]),
        ("Descrizione Campione:", dati_gen["campione"]),
        (
            "Data Prelievo / Prova:",
            f"Prelievo: {dati_gen['data_prelievo']}   |   Esecuzione Prova: {dati_gen['data_prova']}",
        ),
        ("Norma / Metodo Rif.:", dati_gen["norma"]),
        ("Strumentazione Impiegata:", dati_gen["strumenti"]),
    ]
    for etichetta, valore in righe_info:
        pdf.set_font("Helvetica", "B", 9)
        pdf.cell(52, 6, _pulisci_testo(etichetta), border=1)
        pdf.set_font("Helvetica", "", 9)
        pdf.cell(0, 6, _pulisci_testo(valore), border=1, ln=True)

    pdf.ln(5)

    # Sezione 2: Tabella Risultati
    pdf.set_font("Helvetica", "B", 10)
    pdf.set_text_color(2, 132, 199)
    pdf.cell(0, 6, "2. RISULTATI DELLE PROVE ESEGUITE", ln=True)

    colonne = list(df_risultati.columns)
    num_col = max(1, len(colonne))
    larghezza_col = 190.0 / num_col

    pdf.set_fill_color(15, 23, 42)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 8.5)
    for col in colonne:
        pdf.cell(larghezza_col, 7, _pulisci_testo(col), border=1, align="C", fill=True)
    pdf.ln()

    pdf.set_text_color(30, 41, 59)
    pdf.set_font("Helvetica", "", 8.5)
    for _, row in df_risultati.iterrows():
        for col in colonne:
            val = row[col] if pd.notna(row[col]) else "-"
            pdf.cell(larghezza_col, 6.5, _pulisci_testo(val), border=1, align="C")
        pdf.ln()

    pdf.ln(4)

    # Riepilogo Calcoli / Esito
    if riepilogo_calcoli:
        pdf.set_fill_color(240, 253, 244)
        pdf.set_font("Helvetica", "B", 9.5)
        pdf.set_text_color(22, 101, 52)
        pdf.multi_cell(0, 6.5, _pulisci_testo(riepilogo_calcoli), border=1, fill=True)
        pdf.ln(4)

    # Note Tecniche
    if note_tecniche and note_tecniche.strip():
        pdf.set_font("Helvetica", "B", 9.5)
        pdf.set_text_color(2, 132, 199)
        pdf.cell(0, 6, "3. OSSERVAZIONI E NOTE TECNICHE", ln=True)
        pdf.set_font("Helvetica", "", 9)
        pdf.set_text_color(30, 41, 59)
        pdf.multi_cell(0, 5.5, _pulisci_testo(note_tecniche))
        pdf.ln(4)

    # Eventuale Foto del Campione
    if foto_bytes:
        if pdf.get_y() > 195:
            pdf.add_page()
        pdf.set_font("Helvetica", "B", 9.5)
        pdf.set_text_color(2, 132, 199)
        pdf.cell(0, 6, "4. DOCUMENTAZIONE FOTOGRAFICA DEL CAMPIONE / PROVA", ln=True)
        with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as tmp_f:
            tmp_f.write(foto_bytes)
            tmp_foto_path = tmp_f.name
        try:
            pdf.image(tmp_foto_path, x=15, y=pdf.get_y() + 2, w=85)
            pdf.ln(65)
        except Exception:
            pass
        finally:
            if os.path.exists(tmp_foto_path):
                os.remove(tmp_foto_path)

    # Riquadri Firme
    if pdf.get_y() > 245:
        pdf.add_page()
    pdf.ln(6)
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_text_color(30, 41, 59)
    pdf.cell(95, 6, "Il Tecnico Sperimentatore", align="C")
    pdf.cell(95, 6, "Il Responsabile Tecnico", align="C", ln=True)
    pdf.set_font("Helvetica", "", 8.5)
    pdf.cell(95, 6, _pulisci_testo(dati_gen["sperimentatore"]), align="C")
    pdf.cell(95, 6, _pulisci_testo(dati_gen["direttore"]), align="C", ln=True)
    pdf.ln(8)
    pdf.cell(95, 6, "_______________________________", align="C")
    pdf.cell(95, 6, "_______________________________", align="C", ln=True)

    return bytes(pdf.output())
