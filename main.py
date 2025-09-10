import os
import time
from deep_translator import GoogleTranslator
from PyPDF2 import PdfReader
from pdfminer.high_level import extract_text
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import io

def traduire_texte(texte, src='auto', dest='fr', max_length=5000):
    traductions = []
    for i in range(0, len(texte), max_length):
        morceau = texte[i:i + max_length]
        try:
            print(f"Traduction du morceau {i//max_length + 1}...")
            traduction = GoogleTranslator(source=src, target=dest).translate(morceau)
            traductions.append(traduction)
            time.sleep(1)
        except Exception as e:
            print(f"⚠️ Erreur pour le morceau {i//max_length + 1}: {e}")
            traductions.append(morceau)
    return " ".join(traductions)

def extraire_texte_pdf(chemin_pdf):
    """
    Extrait le texte d'un fichier PDF.
    Utilise pdfminer.six pour une extraction fiable.
    """
    print(f"Extraction du texte depuis {chemin_pdf}...")
    return extract_text(chemin_pdf)

def creer_pdf_traduction(texte, chemin_sortie):
    """
    Crée un PDF avec le texte traduit.
    Utilise ReportLab pour générer le fichier.
    """
    print(f"Création du PDF traduit: {chemin_sortie}")
    packet = io.BytesIO()
    can = canvas.Canvas(packet, pagesize=letter)
    can.setFont("Helvetica", 12)

    # Position initiale pour le texte
    y = 750
    margin = 50
    line_height = 15

    for ligne in texte.split('\n'):
        if y < margin:  # Nouvelle page si on atteint le bas
            can.showPage()
            y = 750
            can.setFont("Helvetica", 12)

        can.drawString(margin, y, ligne)
        y -= line_height

    can.save()
    packet.seek(0)
    return packet

def traduire_pdf(chemin_entree, chemin_sortie):
    """
    Traduit un PDF en entier:
    1. Extrait le texte.
    2. Le traduit.
    3. Crée un nouveau PDF avec la traduction.
    """
    try:
        texte_original = extraire_texte_pdf(chemin_entree)
        if not texte_original.strip():
            print(f"⚠️ Aucune texte extrait de {chemin_entree}. PDF vide ou scanné ?")
            return

        texte_traduction = traduire_texte(texte_original)

        pdf_traduction = creer_pdf_traduction(texte_traduction, chemin_sortie)
        with open(chemin_sortie, "wb") as f:
            f.write(pdf_traduction.getbuffer())

        print(f"✅ Traduction terminée: {chemin_sortie}")

    except Exception as e:
        print(f"❌ Erreur lors de la traduction de {chemin_entree}: {e}")

def traiter_dossier(dossier_entree, dossier_sortie):
    """
    Traite tous les PDF d'un dossier:
    - Crée le dossier de sortie s'il n'existe pas.
    - Traduit chaque PDF et sauvegarde la traduction.
    """
    os.makedirs(dossier_sortie, exist_ok=True)

    for fichier in os.listdir(dossier_entree):
        if fichier.lower().endswith(".pdf"):
            chemin_entree = os.path.join(dossier_entree, fichier)
            chemin_sortie = os.path.join(dossier_sortie, f"traduction_{fichier}")

            print(f"\n--- Traitement de {fichier} ---")
            traduire_pdf(chemin_entree, chemin_sortie)

if __name__ == "__main__":
    # Dossiers d'entrée et de sortie
    DOSSIER_ENTREE = "dossier_entree"
    DOSSIER_SORTIE = "dossier_sortie"

    print("🚀 Début du traitement des PDF...")
    traiter_dossier(DOSSIER_ENTREE, DOSSIER_SORTIE)
    print("\n✨ Tous les PDF ont été traités !")
