'''
===========================================
SKRIPT ZUR BEREINIGUNG DER NAMED ENTITY RECOGNITION-ERGEBNISSE
===========================================
KONTEXT: Code zugehörig zur Masterarbeit: "Das inventarisierte Gedächtnis: Ein Digital-Humanities-Workflow zur automatisierten Erschließung musealer Metadaten am Beispiel des „Catalogue des Photographies“ (1940–1966)" (Digital Humanities, Universität Trier)
AUTORIN: Rebecca Daniel

BESCHREIBUNG:
Dieses Skript bereinigt, normalisiert und validiert extrahierte NER-Ergebnisse basierend auf einer vorherigen manuellen Fehleranalyse

SYSTEMVORAUSSETZUNGEN & DATEIEN
- Python 3.x (entwickelt und getestet unter Python 3.12)
- Installation von pandas (https://pypi.org/project/pandas/, pip install pandas)
- weitere Bibliotheken standardmäßig in Python enthalten
- Eingabedatei (INPUT_CSV; im selben Verzeichnis)
- Automatisch generierte Datei: OUTPUT_CSV

'''



import pandas as pd
import re
import unicodedata

# 1. Dateipfade definieren
INPUT_CSV = r"extrahierte_entitaeten_hybrid_geo_mat.csv"
OUTPUT_CSV = r"ner_results_CLEANED.csv"

df = pd.read_csv(INPUT_CSV, encoding="utf-8")
print(f"Ursprüngliche Zeilenanzahl: {len(df)}")

# ---------------------------------------------------------
# 1. MAPPINGS & REGELWERKE
# ---------------------------------------------------------


GLOBAL_RELABEL_MAPPINGS = {
    "musee de luxembourg": "LOC",
    "luxembourg": "LOC",
    "sarcophage": "ARCH",
    "silhouette": "ICO",
    "viaduc": "ARCH",
    "vue partielle": "ICO",
    "vue generale": "ICO",
    "poterie": "MAT",
    "moulage": "MAT",
    "plume": "MAT",
    "jardin": "ARCH",
    "paysage": "ICO",
    "monument funeraire": "ARCH",
    "consolatrix": "ICO",
    "age du fer": "ICO",
    "fleur": "ICO"

    

    
}

# Manuelle Korrekturen von Modell-Fehlzuweisungen
# Struktur: (normalisierter_text, altes_label): neues_label
RELABEL_MAPPINGS = {
    ("peint", "ICO"): "MAT",
    ("peinture", "ICO"): "MAT",
    ("pierre", "ICO"): "MAT",
    ("pierres", "ICO"): "MAT",
    ("sculp", "ICO"): "MAT",
    ("sculpture", "ICO"): "MAT",
    ("interieur", "ICO"): "ARCH",
    ("marche-aux-herbes", "MISC"): "LOC",
    ("vestiges de fresques", "ORG"): "MAT",
    ("vierge", "PER"): "ICO",
    ("peint", "PER"): "MAT",
    ("facade", "PER"): "ARCH",
    ("cathedrale", "PER"): "ARCH",
    ("hotel", "PER"): "ARCH",
    ("barrage", "PER"): "ARCH",
    ("autel", "PER"): "ARCH",
    ("escalier panneau sculpte", "ICO"): "ARCH",
    ("gallo-rom", "ARCH"): "ICO",
    ("calvaire", "ARCH"): "ICO",
    ("prenzebierg", "ICO"): "LOC",
    ("portail", "ICO"): "ARCH",
    ("peinture", "PER"): "MAT",
    ("basilique", "PER"): "ARCH",
    ("pont adolphe", "ARCH"): "LOC",
    ("plan", "ARCH"): "ICO", 
    ("p.e. de mansfeld", "MAT"): "PER",
    ("interieur", "MAT"): "ARCH", 
    ("vestiges de fresques", "MAT"): "ARCH",
    ("cenotaphe", "PER"): "ARCH",
    ("croix", "PER"): "ICO",
    ("rois mages", "PER"): "ICO",
    ("corniche", "PER"): "ICO",
    ("blockhausen", "PER"): "LOC",
    ("christ", "PER"): "ICO",
    ("adr. d'huart", "ARCH"): "PER",
    ("tableau", "ARCH"): "MAT",
    ("panneau", "ARCH"): "MAT",
    ("plateau du rham", "ARCH"): "LOC",
    ("porte mansfeld", "ARCH"): "LOC",
    ("porte de treves", "ARCH"): "LOC",
    ("palais grand-ducal", "ARCH"): "LOC",
    ("pont sur l'our", "ARCH"): "LOC",
    ("palais de justice", "ARCH"): "LOC",
    ("porte des trois-tours", "ARCH"): "LOC",
    ("place d'armes", "ARCH"): "LOC",
    ("inscription", "ARCH"): "ICO",
    ("lion", "ARCH"): "ICO",
    ("pont sur l'alzette", "ARCH"): "LOC",
    ("place guillaume", "ARCH"): "LOC",
    ("epone", "ARCH"): "ICO",
    ("palais municipal", "ARCH"): "LOC",
    ("pont a dos d'ane", "ARCH"): "LOC",
    ("rue de l'eau", "ARCH"): "LOC",
    ("rue chimay", "ARCH"): "LOC",
    ("monument funeraire", "PER"): "ARCH",
    ("marche-aux-poissons", "PER"): "LOC",
    ("musee de luxembourg", "PER"): "LOC",
    ("france", "PER"): "LOC",
    ("minerve", "PER"): "ICO",
    ("jean nepomucene", "PER"): "ICO",
    ("resurrection", "PER"): "ICO",
    ("fronton", "MAT"): "ARCH",
    ("mohr de waldt", "MAT"): "PER",
    ("brasserie", "MAT"): "ARCH",
    ("inscription", "MAT"): "ICO",
    ("henri", "LOC"): "PER",
    ("lithographie", "LOC"): "MAT",
    ("assiette", "LOC"): "MAT",
    ("marche", "LOC"): "ARCH",
    ("parc", "LOC"): "ARCH",
    ("monnaie", "LOC"): "ICO",
    ("hotel", "LOC"): "ARCH",
    ("musee du luxembourg", "ORG"): "LOC", 
    ("erasmy", "LOC"): "PER",
    ("ange", "LOC"): "ICO",
    ("eglise", "LOC"): "ARCH",
    ("chateau de blockhausen", "PER"): "LOC",
    ("musee du luxembourg", "PER"): "LOC",
    ("marie adelaide", "LOC"): "PER",
    ("weydert", "LOC"): "PER",
    ("homme", "LOC"): "ICO",
    ("kutter", "LOC"): "PER",
    ("guillaume", "LOC"): "PER",
    ("jesus", "LOC"): "ICO",
    ("nico klopp", "LOC"): "PER",
    ("biwer", "LOC"): "PER",
    ("romain", "LOC"): "ICO",
    ("sinner", "LOC"): "PER",
    ("sure", "PER"): "LOC",
    ("plateau du rham", "PER"): "LOC",
    ("panorama", "PER"): "ICO",
    ("puits", "PER"): "ARCH",
    ("pieta", "PER"): "ICO",
    ("ganterie reinhard", "PER"): "LOC",
    ("fontaine", "PER"): "ARCH",
    ("hall d'entree", "PER"): "ARCH",
    ("presbytere", "PER"): "ARCH",
    ("prague", "PER"): "LOC",
    ("jeune fille", "PER"): "ICO",
    ("coucy", "PER"): "LOC",
    ("amberloup", "PER"): "LOC",
    ("avioth", "PER"): "LOC",
    ("vitrail", "PER"): "ARCH",
    ("tours", "PER"): "ARCH",
    ("place", "PER"): "ARCH",
    ("route", "PER"): "ARCH",
    ("prisons", "PER"): "ARCH",
    ("avenue de la liberte", "PER"): "LOC",
    ("hockelstour", "PER"): "LOC",
    ("eifel", "PER"): "LOC",
    ("aile de batiment", "PER"): "ARCH",
    ("verlorenkost", "PER"): "LOC",
    ("venise", "PER"): "LOC",
    ("esch sur alzette temple israelite", "PER"): "LOC",
    ("paris. cathedrale", "PER"): "LOC",
    ("r. notre-dame", "PER"): "LOC",
    ("musee national", "PER"): "LOC",
    ("r. notre-dame", "PER"): "LOC",
    ("musee d'histoire naturelle", "PER"): "LOC",
    ("musee diocesain", "PER"): "LOC",
    ("marienthalerhof", "PER"): "LOC",
    ("minieres heintzeberg", "PER"): "LOC",
    ("jube", "PER"): "ARCH",
    ("hospice", "PER"): "ARCH"


}

# RegEx zur Erkennung von Heiligenpräfixen für Heuristik
SAINT_PREFIX_REGEX = re.compile(
    r'^(st\.|ste\.|st|ste)\s+', 
    flags=re.IGNORECASE
)

# Kernwortlisten für die Komposita-Reduktion (normalisiert)
CORE_MATERIALS = {"pierre", "bronze", "fer", "marbre", "bois", "or", "argent", "cuivre", "plomb", "terre", "poterie"}
CORE_ARCH_OBJECTS = {"stele", "chapelle", "eglise", "chateau", "mur", "colonne", "arc", "cippe", "altar", "altare"}

# Blacklist
EXACT_BLACKLIST = {
    "PSH", "psh", "p.", "LXX", "pp.", "petit", "prov", "inconnu", "cavalcade", "restauration", "jean", "henri", "reconstruction"
}

# Französische Stoppwörter & Artikel (falls sie als eigenständige Entität erkannt werden)
FRENCH_STOPWORDS = {
    "le", "la", "les", "un", "une", "des", "de", "du", "d'", "l'", 
    "et", "en", "au", "aux", "sur", "sous", "par", "pour", "dans"
}

# Regex zum Entfernen von führenden französischen Artikeln/Präpositionen (z. B. "l'Épone" -> "Épone")
LEADING_ARTICLES_REGEX = re.compile(
    r'^(l\'|d\'|un\s+|une\s+|le\s+|la\s+|les\s+|des\s+|de\s+|du\s+)', 
    flags=re.IGNORECASE
)


# Regex für angehängte Suffixe und Klammern
SUFFIX_CLEANUP_REGEX = re.compile(
    r'\s*\b(etc\.|etc|fragm\.|fragm|fragment)\b|\s*\([^)]*\)', 
    flags=re.IGNORECASE
)


# Wörterbuch für Schreibweisen-Varianzen und Abkürzungen (normalisiert)
CANONICAL_MAPPINGS = {
    "luxbg": "luxembourg",
    "luxembg": "luxembourg",
    "luxemburg": "luxembourg",
    "vierge et enfant": "vierge a l'enfant",
    "vierge a l": "vierge a l'enfant",
    "barrage d": "barrage",
    "peint": "peinture",
    "sculp": "sculpture",
    "egl": "eglise",
    "pierres": "pierre",
    "est; corniche": "corniche",
    "inter": "interieur",
    "blockhausen": "chateau de blockhausen",
    "* ste barbe": "ste barbe",
    "chap": "chapelle",
    "palais g.d": "palais grand-ducal",
    "palais g.-d": "palais grand-ducal",
    "egl. st": "eglise",
    "egl. par": "eglise",
    "porte des trois tours": "porte des trois-tours",
    "pl. d'armes": "place d'armes",
    "pont sur l": "pont sur l'alzette",
    "mon. fun": "monument funeraire",
    "mon. funer": "monument funeraire",
    "cimet": "cimetiere",
    "maisons": "maison",
    "pl. guillaume": "place guillaume",
    "porte d": "porte",
    "poteries de": "poterie",
    "poissons": "marche-aux-poissons",
    "marche aux poissons": "marche-aux-poissons",
    "brincour": "b. brincour",
    "ivoir": "ivoire",
    "poteries": "poterie",
    "inscript": "inscription",
    "lith": "lithographie",
    "rouge": "place du puits rouge",
    "place de la": "place de la gare",
    "roosevelt": "boulevard roosevelt",
    "bd roosevelt": "boulevard roosevelt",
    "musee de": "musee du luxembourg",
    "musee": "musee du luxembourg",
    "musee de l'etat": "musee du luxembourg",
    "musee de luxembourg": "musee du luxembourg",
    "nico": "nico klopp",
    "charles": "charles vi",
    "fleurs dans": "fleur",
    "poterie de noppelt": "poterie",
    "poterie assiette": "poterie",
    "poterie. bouteille": "poterie",
    "vue partielle d'une salle": "vue partielle",
    "fleurs": "fleur",
    "paysage de l": "paysage",
    "consolatrice": "consolatrix",
    "liberte": "avenue de la liberte",
    "fresez": "j.b. fresez",
    "paul michel fresez fils": "paul michel fresez",
    "elisabeth": "elisabeth de luxembourg",
    "duc de": "guillaume iv",
    "age du": "age du fer",
    "s.-alzette temple": "esch sur alzette temple israelite",
    "musee d'hist": "musee d'histoire naturelle",
    "musee d'histoire": "musee d'histoire naturelle",
    "velbruck": "de velbruck",
    "b. de velbruck": "de velbruck",
    "selig": "c.w. selig",
    "marie-adelzide": "marie-adelaide de luxembourg",
    "m. adelaide": "marie-adelaide de luxembourg",
    "marie adelaide": "marie-adelaide de luxembourg",
    "m. adelaide": "marie-adelaide de luxembourg",
    "marie - adelaide": "marie-adelaide de luxembourg",
    "s.a.r. marie-adelaide": "marie-adelaide de luxembourg",
    "princesse adelaide": "marie-adelaide de luxembourg",
    "g.d. adelaide": "marie-adelaide de luxembourg",
    "g.d. adolaide": "marie-adelaide de luxembourg",
    "f. d'huart": "ferd. d'huart",
    "f. d’huart": "ferd. d'huart",
    "f d'huart": "ferd. d'huart",
    "h. rabinger": "harry rabinger",
    "harry rabinger:(passage": "harry rabinger",
    "kutter": "jos. kutter",
    "j. kutter": "jos. kutter",
    "n. liez": "nic. liez",
    "j. jacoby": "jean jacoby",
    "jacoby": "jean jacoby",
    "tremont": "a. tremont",
    "d. lang": "dom. lang",
    "j. meyers": "josy meyers",
    "jos. meyers": "josy meyers",
    "j meyers": "josy meyers",
    "m. joseph meyers": "josy meyers",
    "j.p. raus": "j. p. raus",
    "jean l’aveugle": "jean l'aveugle"



}


# Wörter, die pro Label komplett ausgeschlossen werden sollen (normalisiert)
LABEL_SPECIFIC_BLACKLIST = {
    "ARCH": {"vue", "fragment", "fragmente", "detail", "interieur", "direction", "feuille", "mais"}, 
    "ICO": {"psh", "etc"},
    "MAT": {"jour de marche", "detail", "foire de", "main", "bleu", "nouveau"},
    "LOC": {"detail de la", "michel", "justice", "recevresse", "orval", "octave", "louis", "bous", "boch", "revers", "maquette des fortifications", "marie", "jacques", "hippocauste"},
    "PER": {"recherches", "ville", "math", "serrure", "vue de", "vieta", "pigeons", "pieces des collect. mischel", "assiette", "miniature", "gres. cruche", "ledesch", "chasuble", "soupiere", "tour", "sur le", "plat ovale", "n. dame", "guillaume"}
}

# ---------------------------------------------------------
# 2. HILFS- UND BEREINIGUNGSFUNKTIONEN
# ---------------------------------------------------------

def remove_accents(text: str) -> str:
    """Entfernt Diakritika für die Normalisierung."""
    nfkd_form = unicodedata.normalize('NFKD', text)
    return "".join([c for c in nfkd_form if not unicodedata.combining(c)])

def clean_entity_text(text: str) -> str:
    """Führt grundlegende textuelle Säuberungen (Suffixe, Artikel, Satzzeichen) durch."""
    if not isinstance(text, str) or not text.strip():
        return ""
    text = SUFFIX_CLEANUP_REGEX.sub("", text)
    text = LEADING_ARTICLES_REGEX.sub("", text)
    text = text.strip(" .,:;!?()[]\"'-")
    return text

def normalize_entity_text(text: str) -> str:
    """Wendet Textbereinigung, Kleinbuchstaben, Akzententfernung und kanonische Mappings an."""
    text = clean_entity_text(text).lower()
    text = remove_accents(text)
    if text in CANONICAL_MAPPINGS:
        text = CANONICAL_MAPPINGS[text]
    return text

def correct_entity_label(row) -> str:
    """Korrigiert Entitäten-Labels über globale Overrides, manuelle Mappings und Heiligen-Heuristik."""
    norm_text = row['Entität_Normalized']
    raw_text = str(row['Gefundene_Entität']).strip()
    current_label = row['Label']
    
    # 1.: Globale Mappings prüfen (unabhängig vom alten Label!)
    if norm_text in GLOBAL_RELABEL_MAPPINGS:
        return GLOBAL_RELABEL_MAPPINGS[norm_text]
    
    # 2. Feste manuelle Mappings prüfen (kombiniert mit altem Label)
    if (norm_text, current_label) in RELABEL_MAPPINGS:
        return RELABEL_MAPPINGS[(norm_text, current_label)]
    
    # 3. Heuristik für Heiligen-Namen (PER -> ICO bei >1 Wort mit Präfix)
    if current_label == "PER" and SAINT_PREFIX_REGEX.match(raw_text):
        if len(raw_text.split()) >= 2:
            return "ICO"
            
    return current_label

def generalize_compound_entities(row):
    """Kürzt zusammengesetzte Entitäten auf vordefinierte Kernwörter unter Ausschluss von Heiligenpräfixen."""
    raw_text = str(row['Gefundene_Entität']).strip()
    clean_text = str(row['Entität_Clean'])
    label = str(row['Label'])
    
    # Ausnahme: Heiligen-Bezeichnungen nicht als Material kürzen
    if raw_text.lower().startswith(("st.", "ste.", "st ", "ste ")):
        return row['Entität_Clean'], label
    
    words = clean_text.split()
    for word in words:
        if word in CORE_MATERIALS:
            return word, "MAT"
    for word in words:
        if word in CORE_ARCH_OBJECTS:
            return word, "ARCH"
            
    return row['Entität_Clean'], label

def is_valid_entity(row) -> bool:
    """Gültigkeitsprüfung: Filtert Mindestlänge, Ziffern, Stoppwörter und Blacklists heraus."""
    raw_text = str(row['Gefundene_Entität']).strip()
    clean_text = str(row['Entität_Clean']).strip()
    clean_lower = clean_text.lower()
    norm_text = normalize_entity_text(clean_text)
    label = str(row['Label']).strip()
    
    if len(clean_text) < 4:
        return False
    if re.search(r'\d', clean_text):  # Ausschluss reiner Zahlen-Artefakte
        return False
    if clean_lower in FRENCH_STOPWORDS:
        return False
    if label in LABEL_SPECIFIC_BLACKLIST and norm_text in LABEL_SPECIFIC_BLACKLIST[label]:
        return False
    if raw_text in EXACT_BLACKLIST or clean_lower in {b.lower() for b in EXACT_BLACKLIST}:
        return False
        
    return True


# ---------------------------------------------------------
# 3. AUSFÜHRUNG DER PIPELINE
# ---------------------------------------------------------

if __name__ == "__main__":
    # Step A: Textuelle Grundbereinigung
    df['Entität_Clean'] = df['Gefundene_Entität'].apply(clean_entity_text)

    # Step B: Zwischen-Normalisierung für die Suche
    df['Entität_Normalized'] = df['Entität_Clean'].apply(normalize_entity_text)

    # Step C1: Label-Korrekturen (Mappings & Heiligen-Heuristik)
    df['Label'] = df.apply(correct_entity_label, axis=1)

    # Step C2: Universelle Komposita-Bereinigung
    processed_results = df.apply(generalize_compound_entities, axis=1)
    df['Entität_Clean'] = [res[0] for res in processed_results]
    df['Label'] = [res[1] for res in processed_results]

    # Aktualisierung der Normalisierung nach Komposita-Kürzung
    df['Entität_Normalized'] = df['Entität_Clean'].apply(normalize_entity_text)

    # Step D: Finaler Gültigkeits- und Filter-Check
    df_valid = df[df.apply(is_valid_entity, axis=1)].copy()

    print(f"Bereinigte Zeilenanzahl (nach Filterung): {len(df_valid)}")

    # Step E: Export
    df_valid.to_csv(OUTPUT_CSV, index=False, encoding="utf-8")
    print(f"Datei gespeichert unter: {OUTPUT_CSV}")

    # ---------------------------------------------------------
    # 4. QUALITÄTSKONTROLLE / TOP-ENTITÄTEN-ANALYSE
    # ---------------------------------------------------------
    print("\n" + "="*50)
    print("TOP-ENTITÄTEN PRO KATEGORIE (NORMALISIERT)")
    print("="*50)

    for label in df_valid['Label'].unique():
        print(f"\n--- Label: {label} ---")
        top_entities = (
            df_valid[df_valid['Label'] == label]['Entität_Normalized']
            .value_counts()
            .head(150)
        )
        for entity, count in top_entities.items():
            print(f"  {entity}: {count}x")