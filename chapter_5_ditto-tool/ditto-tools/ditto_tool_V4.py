"""
===============================================================================
DITTO-TOOL – SEMIAUTOMATISCHE DITTO-BEREINIGUNG (Version 4) 
================================================================================
KONTEXT:    Code zugehörig zur Masterarbeit "Das inventarisierte Gedächtnis: Ein Digital-Humanities-Workflow zur automatisierten Erschließung musealer Metadaten am Beispiel des „Catalogue des Photographies“ (1940–1966)" (Digital Humanities, Universität Trier)
AUTORIN:    Rebecca Daniel 


BESCHREIBUNG:
Dieses Skript dient zur Ersetzung von Ditto-Zeichen zu Beginn einer Tabellezeile durch das erste Wort in der Kontextzeile, also der Zeile über der Ditto-Zeile.


SYSTEMVORAUSSETZUNGEN & DATEIEN
- Python 3.x (entwickelt und getestet unter Python 3.12)
- Installation von pandas (https://pypi.org/project/pandas/, pip install pandas)
- weitere Bibliotheken standardmäßig in Python enthalten
- Eingabedatei (ORIGINAL_FILE; im selben Verzeichnis)
- Automatisch generierte Dateien: "progress.json (Fortschritt), Arbeitsdatei (WORK_FILE)


UPDATES IN VERSION 4: 
1. Wechsel von CLI zu GUI mit Einrichtung des GUI-Setups
2. Hinzufügen von "Copy Current" und "Copy Previous" Button
3. Sicherung bei Verwechslung von "Change" und "Replace"-Aktionen: Wenn Inhalt des Textfeldes geändert ist und "Replace" geklickt wird, wird das als "Change" interpretiert



"""

import tkinter as tk
from tkinter import ttk
import pandas as pd
import json
import os
import re

# ----------------------------
# Konfiguration
# ----------------------------
WORK_FILE = "data_catalogue_des_photographies_redacted_cleaned.csv" 
ORIGINAL_FILE = "data_catalogue_des_photographies_redacted.csv"
PROGRESS_FILE = "progress.json"

DITTO_CHARS = '"„”\'′'
MISCELLANEOUS_WORDS = {"à", "au", "aux", "de", "des", "du", "la", "le", "les", "en", "ste", "st"} #Umbenennung der Variable um Wörter besser abzubilden 

# ----------------------------
# Hilfsfunktionen
# ----------------------------
def load_progress(file=PROGRESS_FILE):
    if os.path.exists(file):
        with open(file, "r", encoding="utf-8") as f:
            return json.load(f).get("last_completed_index", -1)
    return -1

def save_progress(index, file=PROGRESS_FILE):
    with open(file, "w", encoding="utf-8") as f:
        json.dump({"last_completed_index": index}, f)

def find_ditto(text):
    if not isinstance(text, str):
        return False
    return bool(re.match(rf'^[{DITTO_CHARS}]', text.strip()))

def count_dittos(text):
    if not isinstance(text, str):
        return 0
    match = re.match(rf'^([{DITTO_CHARS}\s]+)', text)
    if not match:
        return 0
    return sum(1 for c in match.group(1) if c in DITTO_CHARS)

def first_n_content_words_with_carry(text, n, carry_words=MISCELLANEOUS_WORDS):
    if not isinstance(text, str):
        return ""
    words = text.strip().split()
    result = []
    content_count = 0

    for word in words:
        normalized = re.sub(r"[^\w']+$", "", word.lower()) #Normalisierung wurde angepasst: Jetzt werden Apostrophe innerhalb von Wörtern beibelassen -> französische Elisionen

        if normalized in carry_words:
            result.append(word)
            continue

        result.append(word)
        content_count += 1

        if content_count >= n:
            break

    return " ".join(result)

def replace_dittos(current, replacement):
    if not isinstance(current, str) or not replacement:
        return current
    cleaned = re.sub(rf'^[{DITTO_CHARS}\s]+', '', current)
    return f"{replacement} {cleaned}".strip()

def strip_leading_dittos(text):
    """
    Entfernt führende Dittos aus Texten, um saubere Textfragmente für "Copy Current"-Aktion bereitzustellen.
    """
    if not isinstance(text, str):
        return text
    return re.sub(rf'^[{DITTO_CHARS}\s]+', '', text)

# ----------------------------
# Daten einlesen & Index-Steuerung
# ----------------------------
if os.path.exists(WORK_FILE):
    df = pd.read_csv(WORK_FILE, sep=";")
    print(f"Resuming from work file: {WORK_FILE}")
else:
    df = pd.read_csv(ORIGINAL_FILE, sep=";")
    print(f"Starting from original file: {ORIGINAL_FILE}")

# Alle Zeilen mit führendem Ditto
ditto_rows = [i for i in range(1, len(df)) if find_ditto(df.loc[i, "sujet"])]

# Letzte bearbeitete Indexnummer aus JSON
last_row = load_progress()

# Bestimme current_idx: erste Zeile in ditto_rows nach last_row
current_idx = 0
if last_row != -1:
    for i, row in enumerate(ditto_rows):
        if row > last_row:
            current_idx = i
            break

current_proposed_replacement = ""

# ----------------------------
# GUI Funktionen
# ----------------------------

# Aktualisiert Tkinter-Progressbar und Label mit aktueller Zeilennummer und prozentualen Fortschritt bezogen auf die Gesamttabelle
def update_progress(idx):
    progress_var.set(idx)
    percent = round(idx / (len(df) - 1) * 100, 1)
    label_progress.config(
        text=f"{idx} / {len(df) - 1}  ({percent} %)"
    )

# Kontextinformationen 
def show_row(idx):
    global current_proposed_replacement

    current = df.loc[idx, "sujet"]
    previous = df.loc[idx - 1, "sujet"]
    img_name = df.loc[idx, "imgName"]

    ditto_count = count_dittos(current)
    replacement = first_n_content_words_with_carry(previous, ditto_count) # Berechnung des Ersetzungsvorschlags
    cleaned_replacement = strip_leading_dittos(replacement)

    current_proposed_replacement = cleaned_replacement

    # UI-Labels
    label_row.config(text=f"Row: {idx}")
    label_img.config(text=f"ImgNo: {img_name}")
    label_current.config(text=f"Current row: {current}")
    label_previous.config(text=f"Previous row: {previous}")
    label_replacement.config(text=f"Proposed replacement: {replacement}")

    text_change.delete("1.0", tk.END)
    text_change.insert("1.0", replacement)

    update_progress(idx)

# Inkrementiert current_idx und ruft show_row() für das nächste Ditto in ditto_rows auf
def next_row():
    global current_idx
    if current_idx < len(ditto_rows) - 1:
        current_idx += 1
        show_row(ditto_rows[current_idx])
    else:
        print("End of ditto rows reached")

# Liest aktuellen Inhalt des Textfeldes aus, speichert Fortschritt und ruft next_row() auf 
def replace_action():
    idx = ditto_rows[current_idx]
    text_now = text_change.get("1.0", tk.END).strip()

    # Sicherung: veränderter Text = Change
    if text_now != current_proposed_replacement:
        df.loc[idx, "sujet"] = text_now
        print(f"Replace interpreted as CHANGE for row {idx}")
    else:
        df.loc[idx, "sujet"] = replace_dittos(df.loc[idx, "sujet"], text_now)
        print(f"Replaced row {idx}")

    save_progress(ditto_rows[current_idx])
    next_row()

# Liest Text in Textfeld aus und überschreibt Tabelleneintrag
def change_action():
    idx = ditto_rows[current_idx]
    new_text = text_change.get("1.0", tk.END).strip()
    df.loc[idx, "sujet"] = new_text
    save_progress(ditto_rows[current_idx])
    print(f"Manually changed row {idx}")
    next_row()

# Speichert Tabelleninhalt als bearbeitet ab, belässt Originalzustand und springt weiter
def skip_action():
    idx = ditto_rows[current_idx]
    save_progress(ditto_rows[current_idx])
    print(f"Skipped row {idx}")
    next_row()

# Entfernt Ditto aus aktueller Zeile und fügt bereinigten Resttext ans Ende des Eingabefeldes an
def copy_current():
    idx = ditto_rows[current_idx]
    cleaned = strip_leading_dittos(df.loc[idx, "sujet"])
    text_change.insert(tk.END, cleaned + " ")

# Leert Eingabefeld und fügt kompletten Text der vorherigen Zeile ein
def copy_previous():
    idx = ditto_rows[current_idx]
    prev_text = df.loc[idx - 1, "sujet"]

    text_change.delete("1.0", tk.END)  # Feld leeren
    text_change.insert("1.0", prev_text)

# Speichert DataFrame als WORK_FILE ab und schließt GUI-Fenster
def quit_action():
    df.to_csv(WORK_FILE, sep=";", index=False)
    print(f"Progress saved and file saved: {WORK_FILE}")
    root.destroy()

# ----------------------------
# GUI SETUP
# ----------------------------
# Hauptfenster
root = tk.Tk()
root.title("Ditto Tool – GUI Version")

# Informations-Labels
label_row = tk.Label(root, text="")
label_row.pack(pady=4)

label_img = tk.Label(root, text="")
label_img.pack(pady=4)

label_current = tk.Label(root, text="", fg="blue", wraplength=900, justify="left")
label_current.pack(pady=4)

label_previous = tk.Label(root, text="", fg="green", wraplength=900, justify="left")
label_previous.pack(pady=4)

label_replacement = tk.Label(root, text="", fg="red")
label_replacement.pack(pady=4)

# Progressbar
progress_var = tk.DoubleVar()
progress_bar = ttk.Progressbar(
    root, variable=progress_var, maximum=len(df) - 1, length=500
)
progress_bar.pack(pady=6)

label_progress = tk.Label(root, text="")
label_progress.pack()

# Copybuttons
frame_copy = tk.Frame(root)
frame_copy.pack(pady=5)

tk.Button(frame_copy, text="Copy Current", command=copy_current, overrelief="solid").pack(side="left", padx=5)
tk.Button(frame_copy, text="Copy Previous", command=copy_previous, overrelief="solid").pack(side="left", padx=5)

# Textfeld
frame_editor = tk.Frame(root)
frame_editor.pack(pady=10)

text_change = tk.Text(frame_editor, width=90, height=5)
text_change.pack(side="left", padx=5)

frame_edit_buttons = tk.Frame(frame_editor)
frame_edit_buttons.pack(side="left", padx=7, fill="y")

tk.Button(frame_edit_buttons, text="Replace", command=replace_action, overrelief="solid").pack(fill="x", pady=7)
tk.Button(frame_edit_buttons, text="Change", command=change_action, overrelief="solid").pack(fill="x", pady=7)

frame_bottom = tk.Frame(root)
frame_bottom.pack(pady=5)

tk.Button(frame_bottom, text="Skip", command=skip_action, overrelief="solid").pack(fill="x", pady=2)
tk.Button(frame_bottom, text="Quit & Save", command=quit_action, overrelief="solid").pack(fill="x", pady=2)

# Startanzeige
show_row(ditto_rows[current_idx])

# Start GUI
root.mainloop()
