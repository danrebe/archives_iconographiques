"""
===============================================================================
DITTO-TOOL – SEMIAUTOMATISCHE DITTO-BEREINIGUNG (Version 5.3)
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


UPDATES IN VERSION 5.3:
1. Überarbeitung der Inline-Ditto Erkennung mit jetzt drei Logiken (SUFFIX, ANKER & FALLBACK)
    - Suffix (höchste Priorität) = Wenn mind. 3 Token am Ende von Ditto- und Kontextzeile gleich sind wird alles vor dem Suffix durch Inhalt der Kontextzeile ersetzt 
    - Anker (mittlere Priorität) = Ergänzung von Ditto-RUNS, also Erkennung von mehreren Dittos hintereinander als eine zusammenhängende Sequenz, mit der jetzt anhand des Ankers so viele Inhaltswörter wie Dittos (abzüglich Stoppwörtern) ersetzt werden
    - Fallback (niedrige Priorität) = Invertierter Fallback wie bei vorherigen Versionen
2. GUI-Erweiterungen:
    - Anzeige, welcher Modus genutzt wurde 
    - "Copy Current"-Button hängt jetzt Originaltext der Ditto-Zeile wieder an den Text im Eingabefeld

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

DITTO_CHARS = '"„”′'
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
    return re.sub(r"[^\w']+$", "", word.lower())

def safe_str(x) -> str:
    return x if isinstance(x, str) else ""

# Ausgliederung der Abfrage, ob Wort ein Ditto-Zeichen ist, um Code lesbarer zu machen 
def is_ditto_token(token: str) -> bool:
    return token in DITTO_CHARS

# Prüfung mit Regex \d+, ob ein Token ausschließlich aus Ziffern besteht -> Wichtig für spätere Suffix-Logik bei Seiten- und Jahreszahlen 
def is_int_token(token: str) -> bool:
    return bool(re.fullmatch(r"\d+", token))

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
    if not isinstance(text, str):
        return ""
    return re.sub(rf'^[{DITTO_CHARS}\s]+', '', text)

# ----------------------------
# Logik für führende Dittos 
# LEADING DITTO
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
    idxs = []
    for i, w in enumerate(words):
        if normalize(w) not in MISCELLANEOUS_WORDS:
            idxs.append(i)
    return idxs

def fallback_end_to_beginning(current_words, previous_words, ditto_index):
    curr_content_idxs = build_content_indices(current_words)
    prev_content_idxs = build_content_indices(previous_words)
    if not curr_content_idxs or not prev_content_idxs:
        return None
    content_to_right = 0
    for idx in curr_content_idxs:
        if idx > ditto_index:
            content_to_right += 1
    pos_from_right = content_to_right + 1
    if pos_from_right <= len(prev_content_idxs):
        prev_idx = prev_content_idxs[-pos_from_right]
        return previous_words[prev_idx]
    return None

def has_any_valid_anchor(curr_words, prev_words) -> bool:
    prev_norm = [normalize(w) for w in prev_words]
    for i, w in enumerate(curr_words):
        if is_ditto_token(w) and i > 0:
            left = curr_words[i - 1]
            if not is_ditto_token(left):
                a = normalize(left)
                if a and a in prev_norm:
                    idx = prev_norm.index(a)
                    if idx + 1 < len(prev_words):
                        return True
    return False

def try_suffix_anchor(current_words, previous_words, min_suffix_len=3):
    if not current_words or not previous_words:
        return None
    # Wenn die letzten Token in einem String auch Dittos sind, ist Matching nicht möglich 
    if any(is_ditto_token(t) for t in current_words[-min(3, len(current_words)):]):
        return None

    i = len(current_words) - 1
    j = len(previous_words) - 1
    matched = 0

    # Rückwertsableich ab Satzende
    while i >= 0 and j >= 0:
        cw = current_words[i]
        pw = previous_words[j]
        if is_ditto_token(cw) or is_ditto_token(pw):
            break
        if cw == pw:
            matched += 1
            i -= 1
            j -= 1
            continue
        # Sonderfall: Zahlen am Satzende (Seiten- und Jahreszahlen), gelten als Treffer, selbst wenn Wert leicht abweicht -> Seitenzahlen sind meist unterschiedlich
        if matched == 0 and is_int_token(cw) and is_int_token(pw):
            matched += 1
            i -= 1
            j -= 1
            continue
        break

    if matched < min_suffix_len:
        return None

    # Präfix aus Vorzeile mit Suffix der aktuellen Zeile kombinieren 
    prev_prefix = previous_words[:len(previous_words) - matched]
    curr_suffix = current_words[len(current_words) - matched:]
    return " ".join(prev_prefix + curr_suffix).strip()

def take_n_content_words_with_carry_from(prev_words, start_idx, n):
    # Anker zählt jetzt keine Stoppwörter
    """
    Übernommen werden die nächsten n-Inhaltswörter der Kontextzeile beginnend nach dem start_idx.
    Stoppwörter sind inbegriffen, aber werden nicht mitgezählt um n zu erreichen. 
    Gibt String oder None zurück.
    """
    if n <= 0:
        return ""
    out = []
    content_count = 0
    for k in range(start_idx + 1, len(prev_words)):
        w = prev_words[k]
        out.append(w)
        if normalize(w) not in MISCELLANEOUS_WORDS:
            content_count += 1
            if content_count >= n:
                break
    if content_count == 0:
        return None
    return " ".join(out).strip()

# ----------------------------
# INLINE: MODI
# ----------------------------
def resolve_inline_dittos_mode(current, previous):
    current = safe_str(current)
    previous = safe_str(previous)

    if not current or not previous:
        return current, "none"

    if not find_inline_ditto(current):
        return current, "none"

    curr_words = current.split()
    prev_words = previous.split()

    # ---- 1) Suffix Anker Modus ----
    suffix_res = try_suffix_anchor(curr_words, prev_words, min_suffix_len=3)
    if suffix_res is not None:
        return suffix_res, "suffix"

    # ---- 2) Anker Modus (RUN-basiert, Stoppwörter nicht gezählt) ----
    if has_any_valid_anchor(curr_words, prev_words):
        prev_norm = [normalize(w) for w in prev_words]
        out = []
        i = 0
        while i < len(curr_words):
            if is_ditto_token(curr_words[i]):
                # Ermittelt die Gesamtlänge des Ditto-Runs  
                run_start = i
                run_len = 0
                while i < len(curr_words) and is_ditto_token(curr_words[i]):
                    run_len += 1
                    i += 1

                # Ermittlung des Anker-Worts vor dem Run
                replacement = None
                if run_start > 0 and not is_ditto_token(curr_words[run_start - 1]):
                    anchor = normalize(curr_words[run_start - 1])
                    if anchor and anchor in prev_norm:
                        a_idx = prev_norm.index(anchor)

                        # Wörter stellen einen Inhaltsraum dar; Stoppwörter werden nicht mitgezählt
                        replacement = take_n_content_words_with_carry_from(
                            prev_words, a_idx, n=run_len
                        )

                # if we can't anchor this run, keep it (no fallback in anchor mode, by design)
                out.append(replacement if replacement else '"')
            else:
                out.append(curr_words[i])
                i += 1

        return " ".join(out), "anchor"

    # ---- 3) Fallback Modus ----
    # Greift nur, wenn weder Suffix noch Anker möglich sind 
    out = []
    for i, w in enumerate(curr_words):
        if is_ditto_token(w):
            rep = fallback_end_to_beginning(curr_words, prev_words, i)
            out.append(rep if rep else w)
        else:
            out.append(w)
    return " ".join(out), "fallback"

# ----------------------------
# Zeilen Auflösungs-Pipeline
# ----------------------------
def resolve_row(current, previous):
    current = safe_str(current)
    previous = safe_str(previous)
    text = resolve_leading_dittos(current, previous)
    text, mode = resolve_inline_dittos_mode(text, previous)
    return text, mode

# ----------------------------
# Differenz-Ermittlung für Texthervorhebung 
# ----------------------------
def find_inserted_words(original, proposed):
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

df["sujet"] = df["sujet"].fillna("")
df["imgName"] = df["imgName"].fillna("")

ditto_rows = [
    i for i in range(1, len(df))
    if find_leading_ditto(df.loc[i, "sujet"]) or find_inline_ditto(df.loc[i, "sujet"])
]

last_row = load_progress()
current_idx = next((i for i, r in enumerate(ditto_rows) if r > last_row), 0)

current_proposed_replacement = ""
current_text = ""
previous_text = ""
current_mode = "none"

# ----------------------------
# GUI Funktionen
# ----------------------------
def update_progress(idx):
    progress_var.set(idx)
    percent = round(idx / (len(df) - 1) * 100, 1) if len(df) > 1 else 0.0
    label_progress.config(text=f"{idx} / {len(df) - 1}  ({percent} %)")

def show_row(idx):
    global current_proposed_replacement, current_text, previous_text, current_mode

    current = safe_str(df.loc[idx, "sujet"])
    previous = safe_str(df.loc[idx - 1, "sujet"]) if idx > 0 else ""
    img = safe_str(df.loc[idx, "imgName"])

    current_text = current
    previous_text = previous

    preview, mode = resolve_row(current, previous)
    current_proposed_replacement = preview
    current_mode = mode

    label_row.config(text=f"Row: {idx}")
    label_img.config(text=f"ImgNo: {img}")
    label_current.config(text=f"Current row: {current}")
    label_previous.config(text=f"Previous row: {previous}")
    label_mode.config(text=f"Inline mode: {mode}")
    label_replacement.config(text=f"Proposed replacement:\n{preview}", fg="red")

    text_change.delete("1.0", tk.END)
    text_change.insert("1.0", preview)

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
        label_replacement.config(text="✔ End of ditto rows reached.", fg="red")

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

def copy_previous():
    text_change.delete("1.0", tk.END)
    text_change.insert("1.0", previous_text)

def copy_current():
    #Aktuelle Zeile wird zum Inhalt im Textfeld hinzugefügt
    current_content = text_change.get("1.0", tk.END).strip()

    if not current_content:
        text_change.insert("1.0", current_text)
        return

    separator = " " if not current_content.endswith(" ") else ""
    text_change.insert(tk.END, separator + current_text)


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

label_mode = tk.Label(root, text="Inline mode: none", fg="black")
label_mode.pack(pady=2)

label_replacement = tk.Label(root, text="", fg="red", wraplength=900, justify="left")
label_replacement.pack(pady=6)

progress_var = tk.DoubleVar()
progress_bar = ttk.Progressbar(root, variable=progress_var, maximum=len(df) - 1, length=500)
progress_bar.pack(pady=6)

label_progress = tk.Label(root, text="")
label_progress.pack()

frame_copy = tk.Frame(root)
frame_copy.pack(pady=4)

tk.Button(frame_copy, text="Copy Previous", command=copy_previous, overrelief="solid", width=15)\
    .pack(side="left", padx=5)
tk.Button(frame_copy, text="Copy Current", command=copy_current, overrelief="solid", width=15)\
    .pack(side="left", padx=5)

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

frame_bottom = tk.Frame(root)
frame_bottom.pack(pady=6)

tk.Button(frame_bottom, text="Skip", command=skip_action, overrelief="solid", width=15)\
    .pack(pady=2)
tk.Button(frame_bottom, text="Quit & Save", command=quit_action, overrelief="solid", width=15)\
    .pack(pady=2)

if ditto_rows:
    show_row(ditto_rows[current_idx])
else:
    label_replacement.config(text="No ditto rows found.", fg="red")

root.mainloop()
