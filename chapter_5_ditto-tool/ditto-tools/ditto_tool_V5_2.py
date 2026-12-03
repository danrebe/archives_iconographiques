"""
===============================================================================
DITTO-TOOL – SEMIAUTOMATISCHE DITTO-BEREINIGUNG (Version 5.2) 
================================================================================
KONTEXT:    Code zugehörig zur Masterarbeit "Das inventarisierte Gedächtnis: Ein Digital-Humanities-Workflow zur automatisierten Erschließung musealer Metadaten am Beispiel des „Catalogue des Photographies“ (1940–1966)" (Digital Humanities, Universität Trier)
AUTORIN:    Rebecca Daniel 


BESCHREIBUNG:
Dieses Skript dient der semiautomatischen Bereinigung von Wiederholungszeichen (Ditto-Zeichen) in Tabellendaten (Spalte 'sujet').
Es verarbeitet sowohl führende Dittos (Leading Dittos) als auch Dittos innerhalb von Texten (Inline Dittos) durch Kontext-Abgleich mit der jeweils vorangegangenen Zeile.


SYSTEMVORAUSSETZUNGEN & DATEIEN
- Python 3.x (entwickelt und getestet unter Python 3.12)
- Installation von pandas (https://pypi.org/project/pandas/, pip install pandas)
- weitere Bibliotheken standardmäßig in Python enthalten
- Eingabedatei (ORIGINAL_FILE; im selben Verzeichnis)
- Automatisch generierte Dateien: "progress.json (Fortschritt), Arbeitsdatei (WORK_FILE)


UPDATES IN VERSION 5.2:
1. Invertierter Fallback: Inhaltswort-Positionen werden ab jetzt vom Satzende rückwärts gezählt
2. Einführung safe_str um fehlende Werte im DataFrame abzufangen
3. GUI-Erweiterungen:
    - "Copy Current"-Button leert Textfeld und fügt Originaltext der aktuellen Zeile ein
    - Absicherung gegen Abbruch des Skripts bei Ende des Datensatzes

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

DITTO_CHARS = '"„”\'′' #Apostroph wurde wieder aufgenommen, Elisionen kommen selten vor
MISCELLANEOUS_WORDS = {
    "à", "au", "aux",
    "de", "des", "du",
    "la", "le", "les",
    "en", "st", "ste"
}

# ----------------------------
# Speicher & Fortschritt
# ----------------------------
def load_progress(file=PROGRESS_FILE):
    if os.path.exists(file):
        with open(file, "r", encoding="utf-8") as f:
            return json.load(f).get("last_completed_index", -1)
    return -1

def save_progress(index, file=PROGRESS_FILE):
    with open(file, "w", encoding="utf-8") as f:
        json.dump({"last_completed_index": index}, f)

# ----------------------------
# Hilfsfunktionen
# Normalisierung & Safe-Strings
# ----------------------------
def normalize(word: str) -> str:
    # Abschließende Satzzeichen für den Vergleich entfernen, Apostrophe innerhalb von Wörtern beibehalten
    return re.sub(r"[^\w']+$", "", word.lower())

def safe_str(x) -> str:
    # Pandas-NaNs liegen als Float vor; als leeren String behandeln
    return x if isinstance(x, str) else ""

# ----------------------------
# DITTO Erkennung 
# ----------------------------
def find_leading_ditto(text):
    return isinstance(text, str) and bool(re.match(rf'^[{DITTO_CHARS}]', text.strip()))

def find_inline_ditto(text):
    return isinstance(text, str) and bool(re.search(rf'(?<!^)[{DITTO_CHARS}]', text))

def count_leading_dittos(text):
    if not isinstance(text, str):
        return 0
    m = re.match(rf'^([{DITTO_CHARS}\s]+)', text)
    return sum(1 for c in m.group(1) if c in DITTO_CHARS) if m else 0

def strip_leading_dittos(text):
    """
    Entfernung von führenden Dittos und Leerzeichen, bevor später der generierte Vorschlag vorgehängt wird -> Nur Position im Code geändert
    """
    if not isinstance(text, str):
        return ""
    return re.sub(rf'^[{DITTO_CHARS}\s]+', '', text)

# ----------------------------
# Logik für führende Dittos
# LEADING DITTOS
# ----------------------------
def first_n_content_words_with_carry(text, n):
    
    if not isinstance(text, str) or n <= 0:
        return ""

    words = text.split()
    result = []
    content_count = 0

    for word in words:
        result.append(word)
        if normalize(word) not in MISCELLANEOUS_WORDS:
            content_count += 1
        if content_count >= n:
            break

    return " ".join(result)

def resolve_leading_dittos(current, previous):
    current = safe_str(current)
    previous = safe_str(previous)

    n = count_leading_dittos(current)
    if n == 0:
        return current

    prefix = first_n_content_words_with_carry(previous, n)
    stripped = strip_leading_dittos(current)
    return f"{prefix} {stripped}".strip()

# ----------------------------
# Logik für Dittos innerhalb einer Zelle
# INLINE DITTO 
# ----------------------------
def build_content_indices(words):
    """
    Gibt Indizes der Inhaltswörter zurück (Stoppwörter sind exkludiert)
    """
    idxs = []
    for i, w in enumerate(words):
        if normalize(w) not in MISCELLANEOUS_WORDS:
            idxs.append(i)
    return idxs

def fallback_end_to_beginning(current_words, previous_words, ditto_index):
    """
    Inventierte Fallback-Logik
    Ab jetzt Zählung von Inhaltswörtern von hinten nach vorne
    Letztes Inhaltswort = Position 1, vorletzes Wort = Position 2, ... 
    

    - current_words: Liste von Tokens in aktueller Ditto-Zelle
    - previous_words: Liste von Tokens in Kontextzelle
    - ditto_index: Index von current_words wo sich die Dittos befinden
    """
    curr_content_idxs = build_content_indices(current_words)
    prev_content_idxs = build_content_indices(previous_words)

    if not curr_content_idxs or not prev_content_idxs:
        return None

    # Das Ditto soll ein Inhaltswort ersetzen. Die Position wird bestimmt in dem gezählt wird,wie viele Inhaltswörter rechts neben dem Ditto stehen 
    content_to_right = 0
    for idx in curr_content_idxs:
        if idx > ditto_index:
            content_to_right += 1
    # Position von rechts berechnen (das letzte Inhaltswort hat Position 1)
    pos_from_right = content_to_right + 1

    # Auf das entsprechende Inhaltwort der Vorzeile von hinten zugreifen
    if pos_from_right <= len(prev_content_idxs):
        prev_idx = prev_content_idxs[-pos_from_right]
        return previous_words[prev_idx]

    return None

def resolve_inline_dittos(current, previous):
    """
    Inline Ditto Logik:
    1) Anker: Wort vor Ditto muss in Kontextzeile vorhanden sein -> Ersetze mit Wort nach Anker in Kontextzeile
    2) Fallback: Von hinten nach vorne mapping der Inhaltswort-Position (Stoppwörter werden beim zählen ignoriert)
    """
    current = safe_str(current)
    previous = safe_str(previous)

    if not current or not previous:
        return current

    curr_words = current.split()
    prev_words = previous.split()
    prev_norm = [normalize(w) for w in prev_words]

    result = []
    for i, word in enumerate(curr_words):
        if word in DITTO_CHARS:
            replacement = None

            # ---- 1) Anker Logik ----
            if i > 0:
                anchor_norm = normalize(curr_words[i - 1])
                if anchor_norm and anchor_norm in prev_norm:
                    a_idx = prev_norm.index(anchor_norm)
                    if a_idx + 1 < len(prev_words):
                        replacement = prev_words[a_idx + 1]

            # ---- 2) Fallback von hinten nach vorne (Inhaltsbasiert) ----
            if replacement is None:
                replacement = fallback_end_to_beginning(curr_words, prev_words, i)

            result.append(replacement if replacement else word)
        else:
            result.append(word)

    return " ".join(result)

# ----------------------------
# Zeilen Auflösungs-Pipeline
# ----------------------------
def resolve_row(current, previous):
    """
    Zweistufige Auflösungs-Pipeline:
    1) Leading dittos
    2) Inline dittos
    """
    current = safe_str(current)
    previous = safe_str(previous)

    text = resolve_leading_dittos(current, previous)
    text = resolve_inline_dittos(text, previous)
    return text

# ----------------------------
# Differenz-Ermittlung für Texthervorhebung 
# ----------------------------
def find_inserted_words(original, proposed):
    """
    Gibt Liste mit Wörtern zurück, die im Vorschlag stehen, aber nicht in der originalen Ditto-Zelle stehen (Tokenbasierter Vergleich).
    """
    original = safe_str(original)
    proposed = safe_str(proposed)

    orig_words = original.split()
    prop_words = proposed.split()

    pool = orig_words.copy()
    inserted = []
    for w in prop_words:
        if w in pool:
            pool.remove(w)
        else:
            inserted.append(w)
    return inserted

# ----------------------------
# Daten laden & Index-Steuerung
# ----------------------------
if os.path.exists(WORK_FILE):
    df = pd.read_csv(WORK_FILE, sep=";")
    print(f"Resuming from work file: {WORK_FILE}")
else:
    df = pd.read_csv(ORIGINAL_FILE, sep=";")
    print(f"Starting from original file: {ORIGINAL_FILE}")

# NaN-Werte vorbeugend bereinigen
if "sujet" in df.columns:
    df["sujet"] = df["sujet"].fillna("")
if "imgName" in df.columns:
    df["imgName"] = df["imgName"].fillna("")

ditto_rows = [
    i for i in range(1, len(df))
    if find_leading_ditto(df.loc[i, "sujet"]) or find_inline_ditto(df.loc[i, "sujet"])
]

last_row = load_progress()
current_idx = next((i for i, r in enumerate(ditto_rows) if r > last_row), 0)

# Globale Variabeln für GUI Hilfsfunktionen
current_proposed_replacement = ""
current_text = ""
previous_text = ""

# ----------------------------
# GUI Funktionen
# ----------------------------

# NEU: Einblendung von Zeilenindex und Fortschritt in Prozent unter dem Progressbar
def update_progress(idx):
    progress_var.set(idx)
    percent = round(idx / (len(df) - 1) * 100, 1) if len(df) > 1 else 0.0
    label_progress.config(text=f"{idx} / {len(df) - 1}  ({percent} %)")

def show_row(idx):
    global current_proposed_replacement, current_text, previous_text

    
    current = safe_str(df.loc[idx, "sujet"])
    previous = safe_str(df.loc[idx - 1, "sujet"]) if idx > 0 else ""
    img = safe_str(df.loc[idx, "imgName"])

    # Abspeichern von Text der Dittozeile (current_text) und der Kontextzeile (previous_text)
    current_text = current
    previous_text = previous

    preview = resolve_row(current, previous)
    current_proposed_replacement = preview

    label_row.config(text=f"Row: {idx}")
    label_img.config(text=f"ImgNo: {img}")
    label_current.config(text=f"Current row: {current}")
    label_previous.config(text=f"Previous row: {previous}")
    label_replacement.config(text=f"Proposed replacement:\n{preview}", fg="red")

    # Fill editor
    text_change.delete("1.0", tk.END) # Löscht Textmarkierungen aus vorherigen Zeilen, bevor neue Wörter hervorgehoben werden 
    text_change.insert("1.0", preview)

    # Highlight inserted words
    text_change.tag_delete("proposed")
    text_change.tag_configure("proposed", background="#fff2a8")

    inserted = find_inserted_words(current, preview)
    for w in inserted:
        start = "1.0"
        while True:
            pos = text_change.search(w, start, stopindex=tk.END)
            if not pos:
                break
            end = f"{pos}+{len(w)}c"
            text_change.tag_add("proposed", pos, end)
            start = end

    update_progress(idx)

def next_row():
    global current_idx
    if current_idx < len(ditto_rows) - 1:
        current_idx += 1
        show_row(ditto_rows[current_idx])
    else:
        label_replacement.config(text="End of ditto rows reached.", fg="red") # Neu: Zeigt Erfolgsmeldung im Label an, anstatt einen Index-Fehler zu werfen

def replace_action():
    idx = ditto_rows[current_idx]
    df.loc[idx, "sujet"] = current_proposed_replacement
    save_progress(idx)
    next_row()

def change_action():
    idx = ditto_rows[current_idx]
    df.loc[idx, "sujet"] = text_change.get("1.0", tk.END).strip()
    save_progress(idx)
    next_row()

def skip_action():
    save_progress(ditto_rows[current_idx])
    next_row()

# Beide Buttons leeren nun zuerst das Eingabefeld und fügen dann den jeweiligen Originaltext ein
def copy_previous():
    text_change.delete("1.0", tk.END)
    text_change.insert("1.0", previous_text)

def copy_current():
    text_change.delete("1.0", tk.END)
    text_change.insert("1.0", current_text)

def quit_action():
    df.to_csv(WORK_FILE, sep=";", index=False)
    print(f"Progress saved and file saved: {WORK_FILE}")
    root.destroy()

# ----------------------------
# GUI SETUP
# ----------------------------
root = tk.Tk()
root.title("Ditto Tool – GUI Version")

label_row = tk.Label(root, text="")
label_row.pack(pady=4)

label_img = tk.Label(root, text="")
label_img.pack(pady=4)

label_current = tk.Label(root, text="", fg="blue", wraplength=900, justify="left")
label_current.pack(pady=4)

label_previous = tk.Label(root, text="", fg="green", wraplength=900, justify="left")
label_previous.pack(pady=4)

label_replacement = tk.Label(root, text="", fg="red", wraplength=900, justify="left")
label_replacement.pack(pady=6)

# Progressbar
progress_var = tk.DoubleVar()
progress_bar = ttk.Progressbar(root, variable=progress_var, maximum=len(df) - 1, length=500)
progress_bar.pack(pady=6)

label_progress = tk.Label(root, text="")
label_progress.pack()

# Copy buttons
frame_copy = tk.Frame(root)
frame_copy.pack(pady=4)

tk.Button(frame_copy, text="Copy Previous", command=copy_previous, overrelief="solid", width=15)\
    .pack(side="left", padx=5)
tk.Button(frame_copy, text="Copy Current", command=copy_current, overrelief="solid", width=15)\
    .pack(side="left", padx=5)

# Editor + Buttons side by side
frame_editor = tk.Frame(root)
frame_editor.pack(pady=10)

text_change = tk.Text(frame_editor, width=90, height=5)
text_change.pack(side="left", padx=5)

frame_edit_buttons = tk.Frame(frame_editor)
frame_edit_buttons.pack(side="left", padx=8, fill="y")

tk.Button(frame_edit_buttons, text="Replace", command=replace_action, overrelief="solid", width=12)\
    .pack(fill="x", pady=6)
tk.Button(frame_edit_buttons, text="Change", command=change_action, overrelief="solid", width=12)\
    .pack(fill="x", pady=6)

# Bottom buttons
frame_bottom = tk.Frame(root)
frame_bottom.pack(pady=6)

tk.Button(frame_bottom, text="Skip", command=skip_action, overrelief="solid", width=15)\
    .pack(pady=2)
tk.Button(frame_bottom, text="Quit & Save", command=quit_action, overrelief="solid", width=15)\
    .pack(pady=2)

# Start
if ditto_rows:
    show_row(ditto_rows[current_idx])
else:
    label_replacement.config(text="No ditto rows found.", fg="red")

root.mainloop()
