"""
===============================================================================
SKRIPT ZUR NAMED ENTITY RECOGNITION - HYBRID-ANSATZ AUF GESAMTDATENSATZ 
================================================================================
KONTEXT:    Code zugehörig zur Masterarbeit "Das inventarisierte Gedächtnis: Ein Digital-Humanities-Workflow zur automatisierten Erschließung musealer Metadaten am Beispiel des „Catalogue des Photographies“ (1940–1966)" (Digital Humanities, Universität Trier)
AUTORIN:    Rebecca Daniel 


BESCHREIBUNG:
Dieses Skript führt die Named Entity Recognition (NER) auf den Gesamtdatensatz durch. Die NER-Pipeline besteht aus zwei Komponenten: 1) Via EntityRuler vorgeschalteter Thesaurus mit GeoNames und Material&Technik 2) Mit Goldstandard fine-getuntes Modell 


SYSTEMVORAUSSETZUNGEN & DATEIEN
- Python 3.x (entwickelt und getestet unter Python 3.12)
- Installation von pandas (https://pypi.org/project/pandas/, pip install pandas)
- Installation von spacy (https://pypi.org/project/spacy/, pip install spacy) und französischem Sprachmodell "fr_core_news_sm"
- weitere Bibliotheken standardmäßig in Python enthalten
- Eingabedatei (INPUT_JSONL_PATH; im selben Verzeichnis)
- fine-tune Modell-Ordner (MODEL_PATH, im selben Verzeichnis)
- Thesaurus/Pattern-Datei (PATTERNS_FILE, im selben Verzeichnis)
- Generierte Datei: OUTPUT_CSV_HYBRID_PATH


"""


import os
import srsly
import spacy
import pandas as pd

# ==========================================
# 1. DATEIPFADE & MODELL LADEN
# ==========================================
INPUT_JSONL_PATH = "iconographiques_fr.jsonl"
MODEL_PATH = "./output_model_v1/model-best"
PATTERNS_FILE = "thesaurus_MAT_LOC.jsonl"          

OUTPUT_CSV_HYBRID_PATH = "extrahierte_entitaeten_hybrid_geo_mat.csv"

if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError(f"FEHLER: Modell unter '{MODEL_PATH}' nicht gefunden!")

if not os.path.exists(INPUT_JSONL_PATH):
    raise FileNotFoundError(f"FEHLER: Datei '{INPUT_JSONL_PATH}' nicht gefunden!")

print(f"Lade feingetuntes Modell aus '{MODEL_PATH}'...")
nlp_hybrid = spacy.load(MODEL_PATH)

# ==========================================
# 2. ENTITY RULER (THESAURI) VORSCHALTEN
# ==========================================
if os.path.exists(PATTERNS_FILE):
    print(f"Schalte kombinierten Thesaurus aus '{PATTERNS_FILE}' VOR das NER-Modell...")
    ruler = nlp_hybrid.add_pipe("entity_ruler", before="ner", config={"overwrite_ents": True})
    ruler.from_disk(PATTERNS_FILE)
    print("Muster erfolgreich geladen.")
else:
    print(f"WARNUNG: Patterns-Datei '{PATTERNS_FILE}' nicht gefunden! Es wird nur das Modell verwendet.")

# ==========================================
# 3. JSONL MIT METADATEN EINLESEN
# ==========================================
print(f"Lese ungelabelte Daten aus '{INPUT_JSONL_PATH}' ein...")
records = list(srsly.read_jsonl(INPUT_JSONL_PATH))
print(f"Insgesamt {len(records)} Dokumente geladen.")

documents = []
for item in records:
    text = item.get("text", "")
    doc_id = item.get("id", "")
    meta = item.get("metadata", {})
    
    if text and text.strip():
        documents.append({
            "id": doc_id,
            "text": text,
            "imgName": meta.get("imgName", ""),
            "negatifPositifNo": meta.get("negatifPositifNo", ""),
            "comment": meta.get("comment", "")
        })

texts_to_process = [d["text"] for d in documents]

# ==========================================
# 4. BATCH-VERARBEITUNG MIT SPACY (HYBRID)
# ==========================================
print("Starte automatische Hybrid-Extraktion mit nlp_hybrid.pipe()...")
extracted_entities = []

for doc_meta, doc in zip(documents, nlp_hybrid.pipe(texts_to_process, batch_size=50)):
    if doc.ents:
        for ent in doc.ents:
            extracted_entities.append({
                "Dokument_ID": doc_meta["id"],
                "Gefundene_Entität": ent.text,
                "Label": ent.label_,
                "Start_Char": ent.start_char,
                "End_Char": ent.end_char,
                "Text": doc.text,
                "Bildname": doc_meta["imgName"],
                "NegativPositiv_Nr": doc_meta["negatifPositifNo"],
                "Kommentar": doc_meta["comment"]
            })

print(f"Fertig! Insgesamt {len(extracted_entities)} Entitäten im Hybrid-Ansatz extrahiert.")

# ==========================================
# 5. EXPORT ALS CSV
# ==========================================
df_results = pd.DataFrame(extracted_entities)

df_results.to_csv(OUTPUT_CSV_HYBRID_PATH, index=False, encoding="utf-8-sig")

print("\n--------------------------------------------------")
print(f"Ergebnisse des Hybrid-Ansatzes wurden gespeichert in: '{OUTPUT_CSV_HYBRID_PATH}'")
print("--------------------------------------------------\n")

df_results.head(10)