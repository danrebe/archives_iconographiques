"""
===============================================================================
Skript für das Ditto-Tool (Version 3) 
================================================================================

Dieses Skript dient zur Ersetzung von Ditto-Zeichen zu Beginn einer Tabellezeile. Das Tool zählt die Ditto-Zeichen am Anfang der Zelle und ersetzt sie durch die gleiche Anzahl an Worten aus der Kontextzelle.
Die Auswahlmöglichkeiten des Programms werden über die Tastatur gesteuert ("[r]eplace / [c]hange / [s]kip / [q]uit? _ ") und kann unterbrochen werden, wobei der Fortschritt in einer JSON Datei gespeichert wird.

Voraussetzungen:
- Installation von pandas (https://pypi.org/project/pandas/, pip install pandas)
- Die Inventarstabelle (ORIGINAL_FILE) sollte im gleichen Ordner wie das Skript liegen

Updates dieser Version: 
- Ergänzung von Stoppwortliste mit Wörtern, die keine eigenen Dittos erhalten haben
- Ersetzung von bisherigem Ersetzungsalogrithmus first_n_words zu first_n_content_words_with_carry mit dem die Stoppwörter als "carry-along" Wörter mit in den Ersetzungsvorschlag genommen werden, ohne zu den n-Wörtern gezählt werden


Mit dem ersten Durchlauf des Codes wird die Fortschrittsdatei ("progress.json") und eine Arbeitsdatei der Tabelle (WORK_FILE) angelegt. 

"""
import pandas as pd
import re
import json
import os

# --------------------------------------------------
# Speichermechanismus
# --------------------------------------------------

def load_progress(file="progress.json"):
    if os.path.exists(file):
        with open(file, "r", encoding="utf-8") as f:
            return json.load(f).get("last_completed_index", -1)
    return -1


def save_progress(index, file="progress.json"):
    with open(file, "w", encoding="utf-8") as f:
        json.dump({"last_completed_index": index}, f)

# --------------------------------------------------
# Carry-along words (Wörter ohne eigenes Ditto)
# --------------------------------------------------
ARTICLES = {"à", "au", "aux",
    "de", "des", "du",
    "la", "le", "les",
    "ste", "st", "et"    ### miscellaneous items
    }

    # Fürs erste nicht genutzt: "l'", "d'"

### Muss kleingeschrieben werden

# --------------------------------------------------
# Ditto-Logik
# --------------------------------------------------

DITTO_CHARS = '"„”\'′'


def find_ditto(text):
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

    return sum(1 for c in match.group(1) if c in DITTO_CHARS)


def first_n_content_words_with_carry(text, n, carry_words=ARTICLES):
    """
    Text der Kontextzeile wird an den Leerzeichen in Wortliste zerlegt, in result werden auszuwählende Wörter aufgenommen und content_count zählt die identifizierten Inhaltswörter.

    """
    if not isinstance(text, str):
        return None

    words = text.strip().split()

    result = []
    content_count = 0 # gezählt werden nur inhaltliche Wörter und keine Carry-Wörter

    for word in words:
        normalized = re.sub(r'[.,;:]+$', '', word.lower()) #Normalisierung: Kleinbuchstaben, Entfernung von Satzzeichen am Wortende -> für erfolgreichen Abgleich mit ARTICLES-Stoppwörtern

        # Carry-word -> übernehmen, aber NICHT zählen
        if normalized in carry_words:
            result.append(word)
            continue

        # Inhaltswort -> übernehmen und zählen
        result.append(word)
        content_count += 1

        # Sobald Ditto-Anzahl erreicht wird, bricht Schleife ab 
        if content_count >= n:
            break

    return " ".join(result)




def replace_dittos(current, replacement):
    """
    Ersetzt Dittos am Anfang und Leerzeichen mit dem korrespondierenden Wörtern.
    """
    if not isinstance(current, str) or not replacement:
        return current

    cleaned = re.sub(rf'^[{DITTO_CHARS}\s]+', '', current)
    return f"{replacement} {cleaned}".strip()


def find_ditto_rows(df, column="sujet"):
    indices = []
    for i in range(1, len(df)):
        if find_ditto(df.loc[i, column]):
            indices.append(i)
    return indices


# --------------------------------------------------
# CLI
# --------------------------------------------------

def check_and_replace(df, indices, start_index=0):
    for idx in indices:
        if idx <= start_index:
            continue

        current = df.loc[idx, "sujet"]
        before = df.loc[idx - 1, "sujet"]
        img_name = df.loc[idx, "imgName"]

        ditto_count = count_dittos(current)

        if ditto_count > 0:
            replacement = first_n_content_words_with_carry(before, ditto_count)
        else:
            replacement = None

        print("\n----------------------------")
        print(f"Row: {idx}")
    
        total_rows = len(df)
        percentage = round(idx / total_rows * 100, 2) 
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
    ORIGINAL_FILE = "table_cleaning1.csv"
    WORK_FILE = "table_leading_carry-along_cleaned.csv"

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

