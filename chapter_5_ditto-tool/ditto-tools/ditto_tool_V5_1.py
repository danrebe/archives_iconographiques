"""
===============================================================================
DITTO-TOOL – SEMIAUTOMATISCHE DITTO-BEREINIGUNG (Version 5.1) 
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


UPDATES IN VERSION 5.1:
1. Einführung der Inline-Ditto Erkennung mit zwei Logiken (ANKER & FALLBACK)
    -> Anker = Wort vor einem Ditto wird als Anker definiert, wenn gleiches Wort in Kontextzeile ist, wird das Wort nach dem Anker als Inhaltswort genutzt 
    -> Fallback = Indexvergleich, Wort in Kontextzeile an der gleichen Stelle wie das Ditto in der Ditto-Zeile wird als Inhaltswort genutzt  
2. GUI-Erweiterungen:
 - Anpassung an der GUI: Highlighting des Vorschlags im Textfeld 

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

DITTO_CHARS = '"„”′' #Apostroph ' wurde entfernt um Elisionen nicht als Ditto zu erkennen
MISCELLANEOUS_WORDS = {
    "à", "au", "aux",
    "de", "des", "du",
    "la", "le", "les",
    "en", "st", "ste"
}

# ----------------------------
# Speicher- & Fortschritt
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
# DITTO Erkennung
# ----------------------------

# Erfasst Zeilen, die mit Ditto beginnen
def find_leading_ditto(text):
    return isinstance(text, str) and bool(re.match(rf'^[{DITTO_CHARS}]', text.strip()))

# Verwendet ein Negative Lookbehind (?<!^), um Dittos zu finden, die nicht am Anfang stehen
def find_inline_ditto(text):
    return isinstance(text, str) and bool(re.search(rf'(?<!^)[{DITTO_CHARS}]', text))

# Zählt, wie viele Dittos am Satzanfang stehen, um zu bestimmen wie viele Worte aus der Kontextzeile geholt werden müssen 
def count_leading_dittos(text):
    if not isinstance(text, str):
        return 0
    m = re.match(rf'^([{DITTO_CHARS}\s]+)', text)
    return sum(1 for c in m.group(1) if c in DITTO_CHARS) if m else 0

# ----------------------------
# Logik für führende Dittos
# LEADING DITTOS
# ----------------------------

def first_n_content_words_with_carry(text, n):
    words = text.split()
    result = []
    content_count = 0

    for word in words:
        normalized = re.sub(r"[^\w']+$", "", word.lower())

        result.append(word)

        if normalized not in MISCELLANEOUS_WORDS:
            content_count += 1

        if content_count >= n:
            break

    return " ".join(result)

def resolve_leading_dittos(current, previous):
    """
    Führende Dittos werden durch den in first_n_content_words_with_carry() erzeugten Text ersetzt und gereinigter Resttext wird in aktuelle Zeile eingefügt
    """
    n = count_leading_dittos(current)
    if n == 0:
        return current

    prefix = first_n_content_words_with_carry(previous, n)
    stripped = re.sub(rf'^[{DITTO_CHARS}\s]+', '', current)
    return f"{prefix} {stripped}".strip()

# ----------------------------
# Logik für Dittos innerhalb einer Zelle
# INLINE DITTO 
# ----------------------------
def normalize(word):
    return re.sub(r"[^\w']+$", "", word.lower()) #Normalisierung: Kleinschreibung, Entfernung von Satzzeichen am Ende

def build_content_index(words):
    """
    Erstellt ein Mapping von Inhaltsword-Index (content_index) und Wort (word).
    Miscellaneous words (Stoppwortliste) erhöhen nicht den Index
    """
    content = []
    idx = 0
    for w in words:
        if normalize(w) not in MISCELLANEOUS_WORDS:
            content.append((idx, w))
            idx += 1
    return content

def resolve_inline_dittos(current, previous):
    """
    Auflösung der Inline-Dittos durch (1) Ankerlogik und (2) Fallback
    """
    # Sichterheitsfeature, falls nichts im String ist 
    if not isinstance(current, str) or not isinstance(previous, str):
        return current
    
    curr_words = current.split()
    prev_words = previous.split()

    prev_content = build_content_index(prev_words)
    result = []

    content_pos = 0

    for i, word in enumerate(curr_words):
        if word in DITTO_CHARS:
            replacement = None

            # ---- Anker-Logik ----
            # Wenn das Ditto hinter einem Wort hinter einem Wort steht, wird dieses als Anker definiert. Existiert Anker in Vorzeile, nimmt Skript das direkt auf den Anker folgende Wort für den Vorschlag 
            if i > 0:
                anchor = normalize(curr_words[i - 1])
                prev_norm = [normalize(w) for w in prev_words]

                if anchor in prev_norm:
                    a_idx = prev_norm.index(anchor)
                    if a_idx + 1 < len(prev_words):
                        replacement = prev_words[a_idx + 1]

            # ---- Fallback: Wort-Position ----
            # Funktioniert Anker nicht, wird in Kontextzeile das Wort an derselben relativen Position gesucht 
            if replacement is None:
                for idx, pw in prev_content:
                    if idx == content_pos:
                        replacement = pw
                        break

            result.append(replacement if replacement else word)
            content_pos += 1 #Für jedes verarbeitete Inhaltswort erhöht sich content_pos um 1 

        else:
            result.append(word)
            if normalize(word) not in MISCELLANEOUS_WORDS:
                content_pos += 1 

    return " ".join(result)

# ----------------------------
# Auflösungs-Pipeline
# ----------------------------
def resolve_row(current, previous):
    """
    Zweistufige Auflösungs-Pipeline:
    1) Leading dittos
    2) Inline dittos
    """
    if not isinstance(current, str):
        return current

    if not isinstance(previous, str):
        previous = ""

    text = resolve_leading_dittos(current, previous)
    text = resolve_inline_dittos(text, previous)
    return text

# ----------------------------
# Entfernung der führenden Dittos für "Copy Current"-Button
# ----------------------------

def strip_leading_dittos(text):
    if not isinstance(text, str):
        return text
    return re.sub(rf'^[{DITTO_CHARS}\s]+', '', text)

# ----------------------------
# Differenz-Ermittlung für Texthervorhebung 
# ----------------------------

def find_inserted_words(original, proposed):
    """
    Gibt Liste mit Wörtern zurück, die im Vorschlag stehen, aber nicht in der originalen Ditto-Zelle stehen (Tokenbasierter Vergleich).
    """
    if not isinstance(original, str) or not isinstance(proposed, str):
        return []

    orig_words = original.split()
    prop_words = proposed.split()

    inserted = []
    orig_counter = orig_words.copy()

    for word in prop_words:
        if word in orig_counter:
            orig_counter.remove(word)
        else:
            inserted.append(word)

    return inserted


# ----------------------------
# Daten laden & Index-Steuerung
# ----------------------------
if os.path.exists(WORK_FILE):
    df = pd.read_csv(WORK_FILE, sep=";")
else:
    df = pd.read_csv(ORIGINAL_FILE, sep=";")

# Neu: Ab jetzt sind Ditto-Zeilen: 1) Zeilen mit Leading Dittos und 2) Zeilen mit Inline-Dittos
ditto_rows = [
    i for i in range(1, len(df))
    if find_leading_ditto(df.loc[i, "sujet"])
    or find_inline_ditto(df.loc[i, "sujet"])
]

last_row = load_progress()
current_idx = next((i for i, r in enumerate(ditto_rows) if r > last_row), 0)

current_proposed_replacement = ""

# ----------------------------
# GUI Funktionen
# ----------------------------
def show_row(idx):
    global current_proposed_replacement

    current = df.loc[idx, "sujet"]
    previous = df.loc[idx - 1, "sujet"]
    img = df.loc[idx, "imgName"]

    preview = resolve_row(current, previous)
    current_proposed_replacement = preview

    label_row.config(text=f"Row: {idx}")
    label_img.config(text=f"ImgNo: {img}")
    label_current.config(text=f"Current row: {current}")
    label_previous.config(text=f"Previous row: {previous}")
    label_replacement.config(text=f"Proposed replacement:\n{preview}", fg="red")

    text_change.delete("1.0", tk.END)
    text_change.insert("1.0", preview)

    # ----------------------------
    # farbliches highlighting vorgeschlagene Einfügungen
    # ----------------------------
    text_change.tag_configure(
    "proposed",
    background="#fff2a8")  


    inserted_words = find_inserted_words(current, preview)

    for word in inserted_words:
        start = "1.0"
        while True:
            pos = text_change.search(word, start, stopindex=tk.END)
            if not pos:
                break
            end = f"{pos}+{len(word)}c"
            text_change.tag_add("proposed", pos, end)
            start = end

def next_row():
    global current_idx
    if current_idx < len(ditto_rows) - 1:
        current_idx += 1
        show_row(ditto_rows[current_idx])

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

def copy_current():
    idx = ditto_rows[current_idx]
    cleaned = strip_leading_dittos(df.loc[idx, "sujet"])
    text_change.insert(tk.END, cleaned + " ")

def copy_previous():
    idx = ditto_rows[current_idx]
    prev_text = df.loc[idx - 1, "sujet"]

    text_change.delete("1.0", tk.END)  # Feld leeren
    text_change.insert("1.0", prev_text)


def quit_action():
    df.to_csv(WORK_FILE, sep=";", index=False)
    root.destroy()

# ----------------------------
# GUI SETUP
# (Punktuelle Optimierungen zu Vers4)
# ----------------------------
root = tk.Tk()
root.title("Ditto Tool – GUI Version")

label_row = tk.Label(root, text="")
label_row.pack(pady=4)

label_img = tk.Label(root, text="")
label_img.pack(pady=4)

label_current = tk.Label(
    root, text="", fg="blue", wraplength=900, justify="left"
)
label_current.pack(pady=4)

label_previous = tk.Label(
    root, text="", fg="green", wraplength=900, justify="left"
)
label_previous.pack(pady=4)

label_replacement = tk.Label(
    root, text="", fg="red", wraplength=900, justify="left"
)
label_replacement.pack(pady=6)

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

# ----------------------------
# Textfeld + Buttons (nebeneinander)
# ----------------------------
frame_editor = tk.Frame(root)
frame_editor.pack(pady=10)

# Textfeld links
text_change = tk.Text(frame_editor, width=90, height=5)
text_change.pack(side="left", padx=5)

# Buttons rechts
frame_edit_buttons = tk.Frame(frame_editor)
frame_edit_buttons.pack(side="left", padx=8, fill="y")

tk.Button(
    frame_edit_buttons,
    text="Replace",
    command=replace_action,
    overrelief="solid",
    width=12
).pack(fill="x", pady=6)

tk.Button(
    frame_edit_buttons,
    text="Change",
    command=change_action,
    overrelief="solid",
    width=12
).pack(fill="x", pady=6)

# ----------------------------
# Skip &  buttons
# ----------------------------
frame_bottom = tk.Frame(root)
frame_bottom.pack(pady=6)

tk.Button(
    frame_bottom,
    text="Skip",
    command=skip_action,
    overrelief="solid",
    width=15
).pack(pady=2)

tk.Button(
    frame_bottom,
    text="Quit & Save",
    command=quit_action,
    overrelief="solid",
    width=15
).pack(pady=2)

# ----------------------------
# Start GUI
# ----------------------------
show_row(ditto_rows[current_idx])
root.mainloop()


