"""
===============================================================================
DITTO-TOOL – SEMIAUTOMATISCHE DITTO-BEREINIGUNG (Version 5.5) 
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


UPDATES IN VERSION 5.5:
1. GUI-Erweiterungen:
    - Jetzt mit nur noch ein "Save&Next"-Button statt "Change" & "Replace"-Buttons 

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
TOKENIZE_REGEX = r"\w+(?:'\w+)?|[^\w\s]"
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
# ----------------------------
def normalize(word: str) -> str:
    return re.sub(r"[^\w']+$", "", word.lower())

def safe_str(x) -> str:
    return x if isinstance(x, str) else ""

def is_ditto_token(token: str) -> bool:
    return token in DITTO_CHARS

def is_int_token(token: str) -> bool:
    return bool(re.fullmatch(r"\d+", token))

def tokenize(text):
    text = safe_str(text)
    return re.findall(TOKENIZE_REGEX, text)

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
    if any(is_ditto_token(t) for t in current_words[-min(3, len(current_words)):]):
        return None

    i = len(current_words) - 1
    j = len(previous_words) - 1
    matched = 0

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
        if matched == 0 and is_int_token(cw) and is_int_token(pw):
            matched += 1
            i -= 1
            j -= 1
            continue
        break

    if matched < min_suffix_len:
        return None

    prev_prefix = previous_words[:len(previous_words) - matched]
    curr_suffix = current_words[len(current_words) - matched:]
    return " ".join(prev_prefix + curr_suffix).strip()


def take_n_content_words_with_carry_from(prev_words, start_idx, n):
    """
    Take the next n content-words from prev_words starting AFTER start_idx.
    Misc words are included but do not count towards n.
    Returns string or None.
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
                run_start = i
                run_len = 0
                while i < len(curr_words) and is_ditto_token(curr_words[i]):
                    run_len += 1
                    i += 1

                replacement = None
                if run_start > 0 and not is_ditto_token(curr_words[run_start - 1]):
                    anchor = normalize(curr_words[run_start - 1])
                    if anchor and anchor in prev_norm:
                        a_idx = prev_norm.index(anchor)
                        replacement = take_n_content_words_with_carry_from(prev_words, a_idx, n=run_len)

                out.append(replacement if replacement else '"')
            else:
                out.append(curr_words[i])
                i += 1

        return " ".join(out), "anchor"

    # ---- 3) Fallback Modus ----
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
df["negatif"] = df["negatif"].fillna("")
df["positif"] = df["positif"].fillna("")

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

def insert_token(token):
    # fügt Token an Cursorposition ein, mit sauberem Spacing
    pos = text_change.index(tk.INSERT)
    before = text_change.get("1.0", pos)
    needs_space = bool(before) and not before.endswith((" ", "\n"))

    # Satzzeichen ohne vorangestelltes Leerzeichen
    if token in [".", ",", ";", ":", ")", "]"]:
        needs_space = False

    text_change.insert(tk.INSERT, (" " if needs_space else "") + token)
    text_change.see(tk.END)

def render_previous_tokens(text):
    """
    Baut die klickbaren Chips für die previous row.
    """
    # alte Chips entfernen
    for w in tokens_inner.winfo_children():
        w.destroy()

    toks = tokenize(text)
    for tok in toks:
        btn = tk.Button(
            tokens_inner,
            text=tok,
            command=lambda t=tok: insert_token(t),
            relief="groove",
            padx=4,
            pady=2
        )
        btn.pack(side="left", padx=2, pady=2)

    # Scroll-Region aktualisieren
    tokens_inner.update_idletasks()
    tokens_canvas.configure(scrollregion=tokens_canvas.bbox("all"))

def on_text_change(event=None):
    # Echtzeiterkennung von Textänderungen 
    current_text_now = text_change.get("1.0", tk.END).strip()
    proposed = (current_proposed_replacement or "").strip()

    if current_text_now == proposed:
        label_save_mode.config(text="(Save mode: proposed)")
    else:
        label_save_mode.config(text="(Save mode: edited)")


def show_row(idx):
    global current_proposed_replacement, current_text, previous_text, current_mode

    current = safe_str(df.loc[idx, "sujet"])
    previous = safe_str(df.loc[idx - 1, "sujet"]) if idx > 0 else ""
    img = safe_str(df.loc[idx, "imgName"])
    negatif = safe_str(df.loc[idx, "negatif"])
    positif = safe_str(df.loc[idx, "positif"])

    current_text = current
    previous_text = previous

    # Chips rendern
    render_previous_tokens(previous)

    preview, mode = resolve_row(current, previous)
    current_proposed_replacement = preview
    current_mode = mode

    label_row.config(text=f"Row: {idx}")
    # Version 5.4
    #label_img.config(text=f"ImgNo: {img}") 
    #label_negatif.config(text=f"Negatif No: {negatif}")

    # Neu Version 5.5 
    label_imginfo.config(
        text =f"ImgNo: {img} || Negatif No: {negatif} || Positif No: {positif}"
    )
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

    label_save_mode.config(text="(Save mode: proposed)")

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

    text_now = text_change.get("1.0", tk.END).strip()
    proposed = (current_proposed_replacement or "").strip()

    # Sicherung: Wenn Textfeld verändert wurde, Save & Next = "edited"
    if text_now != proposed:
        df.loc[idx, "sujet"] = text_now
        print(f"Save interpreted as EDITED for row {idx}")
    else:
        df.loc[idx, "sujet"] = proposed
        print(f"Saved PROPOSED for row {idx}")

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
    # Append (wenn du willst, kannst du hier auch replace machen)
    current_content = text_change.get("1.0", tk.END).strip()
    if not current_content:
        text_change.insert("1.0", previous_text)
        return
    separator = " " if not current_content.endswith(" ") else ""
    text_change.insert(tk.END, separator + previous_text)

def copy_current():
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

#label_img = tk.Label(root, text="")
#label_img.pack(pady=4)

#label_negatif = tk.Label(root, text="")
#label_negatif.pack(pady=4)
# beide oberen label in eins gepackt 
label_imginfo = tk.Label(root, text="")
label_imginfo.pack(pady=4)


label_current = tk.Label(root, text="", fg="blue", wraplength=900, justify="left")
label_current.pack(pady=4)

label_previous = tk.Label(root, text="", fg="green", wraplength=900, justify="left")
label_previous.pack(pady=4)

# --- Token Chips (scrollbar) ---
frame_tokens = tk.Frame(root)
frame_tokens.pack(pady=6, fill="x")

tokens_canvas = tk.Canvas(frame_tokens, height=40)
tokens_canvas.pack(side="top", fill="x", expand=True)

tokens_scroll = ttk.Scrollbar(frame_tokens, orient="horizontal", command=tokens_canvas.xview)
tokens_scroll.pack(side="bottom", fill="x")

tokens_canvas.configure(xscrollcommand=tokens_scroll.set)

tokens_inner = tk.Frame(tokens_canvas)
tokens_window = tokens_canvas.create_window((0, 0), window=tokens_inner, anchor="nw")

def _resize_tokens_inner(event):
    tokens_canvas.configure(scrollregion=tokens_canvas.bbox("all"))

tokens_inner.bind("<Configure>", _resize_tokens_inner)

label_mode = tk.Label(root, text="Inline mode: none", fg="black")
label_mode.pack(pady=2)

label_replacement = tk.Label(root, text="", fg="red", wraplength=900, justify="left")
label_replacement.pack(pady=6)

label_save_mode = tk.Label(root, text="", fg="gray")
label_save_mode.pack(pady=2)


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

text_change.bind("<KeyRelease>", on_text_change)
# Binding ermöglicht die verzögerungsfreie Prüfung auf Textänderung bei jedem Tastendruck im Textfeld


frame_edit_buttons = tk.Frame(frame_editor)
frame_edit_buttons.pack(side="left", padx=8, fill="y")

tk.Button(frame_edit_buttons, text="Save & Next", command=replace_action, overrelief="solid", width=12)\
    .pack(fill="x", pady=6)

### Auskommentiert, um zu testen ob ein Button besser als zwei sind 
# tk.Button(frame_edit_buttons, text="Change", command=change_action, overrelief="solid", width=12)\
#    .pack(fill="x", pady=6)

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