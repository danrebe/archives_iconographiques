"""
===============================================================================
DITTO-TOOL – SEMIAUTOMATISCHE DITTO-BEREINIGUNG (Version 2) 
================================================================================
KONTEXT:    Code zugehörig zur Masterarbeit "Das inventarisierte Gedächtnis: Ein Digital-Humanities-Workflow zur automatisierten Erschließung musealer Metadaten am Beispiel des „Catalogue des Photographies“ (1940–1966)" (Digital Humanities, Universität Trier)
AUTORIN:    Rebecca Daniel 


BESCHREIBUNG:
Dieses Skript dient der semiautomatischen Bereinigung von Wiederholungszeichen (Ditto-Zeichen) in Tabellendaten (Spalte 'sujet').
Es verarbeitet die führenden Dittos (Leading Dittos) zu Beginn einer Tabellezeile durch das erste Wort in der Kontextzeile, also der Zeile über der Ditto-Zeile.
Die Auswahlmöglichkeiten des Programms werden über die Tastatur gesteuert ("[r]eplace / [c]hange / [s]kip / [q]uit? _ "). Der Bearbeitungsfortschritt wird in einer Fortschrittsdatei gespeichert.


SYSTEMVORAUSSETZUNGEN & DATEIEN
- Python 3.x (entwickelt und getestet unter Python 3.12)
- Installation von pandas (https://pypi.org/project/pandas/, pip install pandas)
- weitere Bibliotheken standardmäßig in Python enthalten
- Eingabedatei (ORIGINAL_FILE; im selben Verzeichnis)
- Automatisch generierte Dateien: "progress.json (Fortschritt), Arbeitsdatei (WORK_FILE)


UPDATES IN VERSION 2:
1. Ab Version 2 Betrachtung von "Leading Dittos", also alle Dittos am Beginn einer Zelle (vorher nur erstes Ditto (Vers1))
2. Dynamische Ersetzung durch Zählung aller Dittos am Anfang einer Zelle (n) und Extraktion genausovieler Wörter von Kontextzelle
3. Löschung von Leerzeichen am Beginn einer Zeile 
4. Anzeige des Bearbeitungsstands im CLI


"""
import pandas as pd
import re
import json
import os


def load_progress(file="progress.json"):
    """
    Speichermechanismus: Prüfung, ob bereits eine progress-Datei existiert.  
    Wenn ja, Auslesung der Zahl, die in "last_completed_index" gespeichert ist 
    Wenn nein, gibt -1 zurück -> Beginn am Anfang
    
    """
    if os.path.exists(file):
        with open(file, "r", encoding="utf-8") as f:
            return json.load(f).get("last_completed_index", -1)
    return -1


def save_progress(index, file="progress.json"):
    with open(file, "w", encoding="utf-8") as f:
        json.dump({"last_completed_index": index}, f)


# --------------------------------------------------
# Ditto-Logik
# --------------------------------------------------

DITTO_CHARS = '"„”\'′' #globale Variable 


def find_ditto(text):
    """
    Gibt "True" zurück, wenn am Anfang einer Zeile ein Anführungszeichen steht, egal welcher Art.
    Gibt "False" zurück, wenn in Zeile kein Text (NaN) oder eine Zahl steht.
    """
    if not isinstance(text, str):
        return False
    return bool(re.match(rf'^[{DITTO_CHARS}]', text.strip()))


def count_dittos(text):
    """
    Zählt aufeinanderfolgende Ditto-Zeichen am Anfang eines Strings und igoniert Leerzeichen.
    """
    if not isinstance(text, str):
        return 0

    match = re.match(rf'^([{DITTO_CHARS}\s]+)', text)
    if not match:
        return 0

    return sum(1 for c in match.group(1) if c in DITTO_CHARS) #Summe der vorgefundenen Ditto-Zeichen 


def first_n_words(text, n):
    """
    Gibt die ersten n Wörter der Kontextzelle zurück. 
    """
    if not isinstance(text, str):
        return None

    words = text.strip().split()
    if len(words) < n: # Wenn Kontextzeile weniger Wörter enthält als Dittos vorhanden sind, schlägt Vorschlag fehl
        return None

    return " ".join(words[:n])


def replace_dittos(current, replacement):
    """
    Ersetzt Dittos am Anfang und Leerzeichen mit dem korrespondierenden Wörtern.
    """
    if not isinstance(current, str) or not replacement:
        return current

    cleaned = re.sub(rf'^[{DITTO_CHARS}\s]+', '', current)
    return f"{replacement} {cleaned}".strip() #Setzt vorgeschlagenen Ersatz vor verbleibenden Resttext der Zeile


def find_ditto_rows(df, column="sujet"):
    """
    Durchsucht Tabelle (Sujet-Spalte) nach Ditto-Zeilen und legt einen Index mit allen Ditto-Zeilen an 
    """
    indices = []
    for i in range(1, len(df)):
        if find_ditto(df.loc[i, column]):
            indices.append(i)
    return indices


# --------------------------------------------------
# CLI
# --------------------------------------------------

def check_and_replace(df, indices, start_index=0):
    """
    Command Line Interface
    Geht alle gefundenen Ditto-Zeilen durch und überspringt Zeilen, die kleiner oder gleich "start_index" sind 
    """
    for idx in indices:
        if idx <= start_index:
            continue

        current = df.loc[idx, "sujet"]
        before = df.loc[idx - 1, "sujet"]
        img_name = df.loc[idx, "imgName"]

        """
        Prüfung, wie viele Dittos am Anfang der aktuellen Zeile stehen. Generiert nur dann einen Ersatzvorschlag, wenn in der Konxtextzeile mindestens genauso viele Wörter stehen.
        """
        ditto_count = count_dittos(current)

        if ditto_count > 0:
            replacement = first_n_words(before, ditto_count)
        else:
            replacement = None

        print("\n----------------------------")
        print(f"Row: {idx}")

        total_rows = len(df)
        percentage = round(idx / total_rows * 100, 2) #Berechnung des Fortschritts innerhalb der gesamten CSV-Tabelle zur besseren Orientierung
        print(f"currenty at {percentage} % of table")


        print(f"ImgNo: {img_name}")
        print("\n----------------------------")
        print(f"Current row: {current}")
        print(f"Previous row: {before}")
        #print(f"Ditto count: {ditto_count}")
        print(f"Proposed replacement: {replacement}")
        print("\n----------------------------")

        choice = input(
            "[r]eplace / [c]hange / [s]kip / [q]uit? _ "
        ).lower()

        # ---- QUIT ----
        if choice == "q":
            save_progress(idx - 1)
            print("Progress saved – Quit.")
            return

        # ---- SKIP ----
        elif choice == "s":
            save_progress(idx)
            print("Skipped")
            continue

        # ---- REPLACE ----
        elif choice == "r":
            if not replacement:
                print("No valid replacement – skipped")
                save_progress(idx)
                continue

            df.loc[idx, "sujet"] = replace_dittos(current, replacement)
            save_progress(idx)
            print("Replaced")

        # ---- MANUAL CHANGE ----
        elif choice == "c":
            new_text = input("New sujet text: ")
            df.loc[idx, "sujet"] = new_text
            save_progress(idx)
            print("Manually changed")

        # ---- FALLBACK ----
        else:
            save_progress(idx)
            print("Invalid input – skipped")


def main():
    WORK_FILE = "data_catalogue_des_photographies_redacted_cleaned.csv" 
    ORIGINAL_FILE = "data_catalogue_des_photographies_redacted.csv"

    # Load correct file
    if os.path.exists(WORK_FILE):
        df = pd.read_csv(WORK_FILE, sep=";")
        print(f"Resuming from work file: {WORK_FILE}")
    else:
        df = pd.read_csv(ORIGINAL_FILE, sep=";")
        print(f"Starting from original file: {ORIGINAL_FILE}")

    start_index = load_progress()
    print(f"Resuming after row {start_index}")

    ditto_rows = find_ditto_rows(df)
    print(f"{len(ditto_rows)} ditto rows found.")

    check_and_replace(df, ditto_rows, start_index)

    df.to_csv(WORK_FILE, sep=";", index=False)
    print(f"File saved: {WORK_FILE}")

main()

