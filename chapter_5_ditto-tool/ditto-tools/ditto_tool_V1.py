"""
===============================================================================
DITTO-TOOL – SEMIAUTOMATISCHE DITTO-BEREINIGUNG (Version 1)
================================================================================
KONTEXT:    Code zugehörig zur Masterarbeit "Das inventarisierte Gedächtnis: Ein Digital-Humanities-Workflow zur automatisierten Erschließung musealer Metadaten am Beispiel des „Catalogue des Photographies“ (1940–1966)" (Digital Humanities, Universität Trier)
AUTORIN:    Rebecca Daniel 


BESCHREIBUNG:
Dieses Skript dient der semiautomatischen Bereinigung von Wiederholungszeichen (Ditto-Zeichen) in Tabellendaten (Spalte 'sujet').
Es verarbeitet das führende Ditto zu Beginn einer Tabellezeile durch das erste Wort in der Kontextzeile, also der Zeile über der Ditto-Zeile.
Die Auswahlmöglichkeiten des Programms werden über die Tastatur gesteuert ("[r]eplace / [c]hange / [s]kip / [q]uit? _ "). Der Bearbeitungsfortschritt wird in einer Fortschrittsdatei gespeichert.


SYSTEMVORAUSSETZUNGEN & DATEIEN
- Python 3.x (entwickelt und getestet unter Python 3.12)
- Installation von pandas (https://pypi.org/project/pandas/, pip install pandas)
- weitere Bibliotheken standardmäßig in Python enthalten
- Eingabedatei (ORIGINAL_FILE; im selben Verzeichnis)
- Automatisch generierte Dateien: "progress.json (Fortschritt), Arbeitsdatei (WORK_FILE)


"""

import pandas as pd
import re
import json
import os

def load_progress(file="progress.json"):
    ''' 
    Speichermechanismus: Prüfung, ob bereits eine progress-Datei existiert.  
    Wenn ja, Auslesung der Zahl, die in "last_completed_index" gespeichert ist 
    Wenn nein, gibt -1 zurück -> Beginn am Anfang
    '''
    if os.path.exists(file):
        with open(file, "r", encoding="utf-8") as f:
            return json.load(f).get("last_completed_index", -1)
    return -1

def save_progress(index, file="progress.json"):
    '''
    Akuteller Index wird in JSON abgespeichert 
    '''
    with open(file, "w", encoding="utf-8") as f:
        json.dump({"last_completed_index": index}, f)

def find_ditto(text):
    '''
    Gibt "True" zurück, wenn am Anfang einer Zeile ein Anführungszeichen steht, egal welcher Art.
    Gibt "False" zurück, wenn in Zeile kein Text (NaN) oder eine Zahl steht.
    '''
    if not isinstance(text, str):
        return False
    
    return bool(re.match(r'^[\"„”\'′]', text.strip()))

def first_word(text):
    '''
    Sucht erstes Wort im Text der Kontextzeile:
    UNICODE wird genutzt um die französischen Akzente richtig zu erkennen. 
    return match.group(1) isoliert erstes Wort und gibt es zurück
    
    '''
    if not isinstance(text, str):
        return None
    
    match = re.match(r'(\w+)', text.strip(), re.UNICODE)
    return match.group(1) if match else None 

def find_ditto_rows(df, row="sujet"):
    '''
    Durchsucht Tabelle (Sujet-Spalte) nach Ditto-Zeilen und legt einen Index mit allen Ditto-Zeilen an 
    
    '''
    indices = []

    for i in range(1, len(df)):
        if find_ditto(df.loc[i, row]):
            indices.append(i)
    
    return indices

def check_and_replace(df, indices, start_index=0):
    '''
    Command Line Interface
    Geht alle gefundenen Ditto-Zeilen durch und überspringt Zeilen, die kleiner oder gleich "start_index" sind 
    
    '''
    for idx in indices:
        if idx <= start_index:
            continue

        '''
        Kontextinformationen für aktuelle Zeile, die anschließend im Terminal angezeigt werden
        '''
        current = df.loc[idx, "sujet"]
        before = df.loc[idx - 1, "sujet"]
        imgName = df.loc[idx, "imgName"]
        replacement = first_word(before)

        print("\n----------------------------")
        print(f"Row: {idx}")
        print(f"ImgNo: {imgName}")
        print(f"Current row: {current}")
        print(f"Previous row: {before}")
        print(f"Possible replacement: {replacement}")

        '''
        Vier Auswahlmöglichkeiten: 
        Beenden (q), Überspringen (s), Ersetzen (r), Manuell Ändern (c)
        '''
        choice = input(
            "[r]eplace / [c]hange / [s]kip / [q]uit? _ "
        ).lower()

        # ---- QUIT ----
        if choice == "q":
            save_progress(idx - 1) # Speichert Zeile vor der aktuellen ab, um am gleichen Punkt weitermachen zu können
            print("Progress saved – Quit.")
            return

        # ---- SKIP ----
        elif choice == "s":
            save_progress(idx) #Speichert Fortschritt
            print("Skipped") #Geht zur nächsten Ditto-Zeile
            continue

        # ---- REPLACE ----
        elif choice == "r":
            if not replacement:
                print("No replacement found – skipped") #Falls Zeile darüber leer war und kein Ersatz gefunden wurde
                save_progress(idx) 
                continue

            df.loc[idx, "sujet"] = replacement + current[1:] #Ersetzt Anführungszeichen mit erstem Wort der Kontextzeile und hängt dann Inhalt der Ditto-Zeile an
            save_progress(idx)
            print("Replaced")

        # ---- MANUAL CHANGE ----
        elif choice == "c":
            new_text = input("New sujet text: ") #Texteingabe des Alternativtextes
            df.loc[idx, "sujet"] = new_text #alter Zelleninhalt wird komplett überschrieben
            save_progress(idx)
            print("Manually changed")

        # ---- FALLBACK ----
        else:
            save_progress(idx)
            print("Invalid input – skipped")


def main():
    # Dateien (liegen mit dem Skript in einem Ordner)
    WORK_FILE = "data_catalogue_des_photographies_redacted_cleaned.csv" 
    ORIGINAL_FILE = "data_catalogue_des_photographies_redacted.csv"

    # 1. Läd Dateien, wobei die Arbeitsdatei bevorzugt wird, sobald es sie gibt 
    if os.path.exists(WORK_FILE):
        df = pd.read_csv(WORK_FILE, sep=";")
        print(f"Resuming from existing work file: {WORK_FILE}")
    else:
        df = pd.read_csv(ORIGINAL_FILE, sep=";")
        print(f"Starting from original file: {ORIGINAL_FILE}")

    # 2. Ruft gespeicherten Index ab
    start_index = load_progress()
    print(f"Resuming after row {start_index}")

    # 3. Dittos suchen
    ditto_rows = find_ditto_rows(df)
    print(f"{len(ditto_rows)} ditto rows found.")

    # 4. Durchlauf starten
    check_and_replace(df, ditto_rows, start_index)

    # 5. Speichert Fortschritt in Workfile
    df.to_csv(WORK_FILE, sep=";", index=False)
    print(f"Cleaned work saved to {WORK_FILE}")

main()
