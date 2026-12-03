'''
===============================================================================
Skript für die Berechnung von Precision, Recall, F1-Score & Ditto-Zeichen
================================================================================

KONTEXT: Code zugehörig zur Masterarbeit: "Das inventarisierte Gedächtnis: Ein Digital-Humanities-Workflow zur automatisierten Erschließung musealer Metadaten am Beispiel des „Catalogue des Photographies“ (1940–1966)" (Digital Humanities, Universität Trier)
AUTORIN: Rebecca Daniel

BESCHREIBUNG:
Dieses Skript liest dreiteilig CSV-Dateien ein und berechnet die Metriken Precision, Recall und deren hamonisches Mittel, den F1-Score pro Seite und global für die gesamte Stichprobe. Zusätzlich werden Anführungszeichen normalisiert und gezählt.

SYSTEMVORAUSSETZUNGEN & DATEIEN
- Python 3.x (entwickelt und getestet unter Python 3.12)
- Installation von Pandas (https://pypi.org/project/pandas/, pip install pandas)
- weitere Bibliotheken standardmäßig in Python enthalten
- Eingabedateien (metrics_data/csvs) im gleichen Verzeichnis

'''


from collections import Counter
import os
import re
import pandas as pd


# --- KONFIGURATION DER DATEINAMEN & TRENNZEICHEN ---
GT_SUFFIX = "_gt.csv"          # Ground Truth
RAW_SUFFIX = "_raw.csv"        # Roh-HTR 
POST_SUFFIX = "-cleaned.csv"   # Post-Processed (Dittos bereinigt)

GT_SEP = ";"                   # Trennzeichen Ground Truth
RAW_SEP = ";"                  # Trennzeichen Roh-HTR (jetzt ebenfalls Semikolon)
POST_SEP = ","                 # Trennzeichen Post-Processed (Cleaned)


def csv_to_text(file_path, sep=","):
    """ Liest eine CSV-Datei ein und fügt alle Zellen in einen Gesamttext zusammen """
    df = pd.read_csv(
        file_path, sep=sep, skiprows=1, header=None, keep_default_na=False
    )
    text_lines = []
    for _, row in df.iterrows():
        row_text = " ".join([str(val).strip() for val in row.values])
        text_lines.append(row_text)
    return "\n".join(text_lines)


def get_words_and_dittos(text):
    """ Normalisiert die Anführungszeichen und isoliert sie als eigene Tokens für den Counter."""
    text_lower = text.lower()
    quotes_pattern = r"[„“»«„]"
    normalized = re.sub(quotes_pattern, '"', text_lower)
    isolated = re.sub(r'([\"])', r' \1 ', normalized)
    words = isolated.split()
    return words


def calculate_metrics_from_words(gt_words, ocr_words):
    """Berechnet Precision, Recall und F1 aus Wortlisten und Ditto-Anzahl"""
    if not gt_words and not ocr_words:
        return 1.0, 1.0, 1.0, 0, 0
    if not gt_words or not ocr_words:
        gt_dittos = gt_words.count('"')
        ocr_dittos = ocr_words.count('"')
        return 0.0, 0.0, 0.0, gt_dittos, ocr_dittos

    gt_counter = Counter(gt_words)
    ocr_counter = Counter(ocr_words)

    gt_dittos = gt_counter['"']
    ocr_dittos = ocr_counter['"']

    intersection = sum((gt_counter & ocr_counter).values())

    precision = intersection / len(ocr_words) if len(ocr_words) > 0 else 0.0
    recall = intersection / len(gt_words) if len(gt_words) > 0 else 0.0
    f1 = (
        2 * (precision * recall) / (precision + recall)
        if (precision + recall) > 0
        else 0.0
    )

    return precision, recall, f1, gt_dittos, ocr_dittos


# --- AUSFÜHRUNG & AUSGABE ---
if __name__ == "__main__":
    folder_path = "."
    all_files = os.listdir(folder_path)

    # Alle Seiten-IDs über die GT-Dateien identifizieren
    page_ids = sorted(
        [f.split(GT_SUFFIX)[0] for f in all_files if f.endswith(GT_SUFFIX)]
    )

    print(f"{len(page_ids)} Seiten mit Ground Truth gefunden.\n")

    # Speicher für globale Listen (Akkumulierung über alle Seiten / Mikro-Mittelwert)
    global_gt_words = []
    global_raw_words = []
    global_post_words = []

    print(f"{'Seite':<10} | {'Typ':<12} | {'Precision':<10} | {'Recall':<10} | {'F1-Score':<10} | {'Dittos GT':<10} | {'Dittos OCR':<10}")
    print("-" * 88)

    for pid in page_ids:
        gt_file = os.path.join(folder_path, f"{pid}{GT_SUFFIX}")
        raw_file = os.path.join(folder_path, f"{pid}{RAW_SUFFIX}")
        post_file = os.path.join(folder_path, f"{pid}{POST_SUFFIX}")

        if not os.path.exists(gt_file):
            continue

        try:
            # Ground Truth laden (Semikolon)
            gt_text = csv_to_text(gt_file, sep=GT_SEP)
            gt_words = get_words_and_dittos(gt_text)
            global_gt_words.extend(gt_words)

            # 1. ROH-HTR (Semikolon)
            if os.path.exists(raw_file):
                raw_text = csv_to_text(raw_file, sep=RAW_SEP)
                raw_words = get_words_and_dittos(raw_text)
                global_raw_words.extend(raw_words)

                p_raw, r_raw, f1_raw, gt_d, raw_d = calculate_metrics_from_words(gt_words, raw_words)
                print(f"{pid:<10} | {'Roh-HTR':<12} | {p_raw:<10.2%} | {r_raw:<10.2%} | {f1_raw:<10.2%} | {gt_d:<10} | {raw_d:<10}")
            else:
                print(f"{pid:<10} | {'Roh-HTR':<12} | Datei {raw_file} fehlt!")

            # 2. POST-PROCESSED / CLEANED (Komma)
            if os.path.exists(post_file):
                post_text = csv_to_text(post_file, sep=POST_SEP)
                post_words = get_words_and_dittos(post_text)
                global_post_words.extend(post_words)

                p_post, r_post, f1_post, gt_d, post_d = calculate_metrics_from_words(gt_words, post_words)
                print(f"{pid:<10} | {'Post-Proc.':<12} | {p_post:<10.2%} | {r_post:<10.2%} | {f1_post:<10.2%} | {gt_d:<10} | {post_d:<10}")
            else:
                print(f"{pid:<10} | {'Post-Proc.':<12} | Datei {post_file} fehlt!")

            print("-" * 88)

        except Exception as e:
            print(f"Fehler bei Seite {pid}: {e}")

    # --- GLOBALE AUSWERTUNG (MIKRO-MITTELWERT) ---
    print("\n" + "=" * 88)
    print("=== GLOBALE ERGEBNISSE (Mikro-Mittelwert über alle Seiten) ===")
    print("=" * 88)

    if global_gt_words and global_raw_words:
        p_g_raw, r_g_raw, f1_g_raw, gt_d_glob, raw_d_glob = calculate_metrics_from_words(
            global_gt_words, global_raw_words
        )
        print(f"{'Roh-HTR (Global)':<25} | Precision: {p_g_raw:.2%} | Recall: {r_g_raw:.2%} | F1-Score: {f1_g_raw:.2%}")

    if global_gt_words and global_post_words:
        p_g_post, r_g_post, f1_g_post, gt_d_glob, post_d_glob = calculate_metrics_from_words(
            global_gt_words, global_post_words
        )
        print(f"{'Post-Processed (Global)':<25} | Precision: {p_g_post:.2%} | Recall: {r_g_post:.2%} | F1-Score: {f1_g_post:.2%}")

    print(f"\n[Info] Gesamtzahl Wörter in Ground Truth: {len(global_gt_words)} (davon Ditto-Zeichen: {global_gt_words.count('\"')})")