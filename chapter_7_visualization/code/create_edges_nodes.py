"""
===============================================================================
SKRIPT ZUR ERSTELLUNG DER NETZWERKDATEN (NODES & EDGES) FÜR GEPHI
===============================================================================
KONTEXT:    Code zugehörig zur Masterarbeit "Das inventarisierte Gedächtnis: Ein Digital-Humanities-Workflow zur automatisierten Erschließung musealer Metadaten am Beispiel des „Catalogue des Photographies“ (1940–1966)" (Digital Humanities, Universität Trier)
AUTORIN:    Rebecca Daniel

BESCHREIBUNG:
Dieses Skript berechnet aus den bereinigten NER-Ergebnissen (`ner_ergebnisse_CLEANED_2410.csv`) die Knoten- und Kantentabellen für die Netzwerkanalyse in Gephi. Dabei werden Entitäten der Kategorien `ORG` und `MISC` ausgeschlossen, die Gesamthäufigkeit
je normalisierter Entität (`Entität_Normalized`) als Knotenattribut berechnet und ungerichtete Kookurrenz-Kanten (`Type = indirected`) innerhalb derselben `Dokument_ID` ab einem Mindestgewicht von 3 (`weight >= 3`) exportiert.

SYSTEMVORAUSSETZUNGEN & DATEIEN:
- Python 3.x (entwickelt und getestet unter Python 3.12)
- Installation von pandas (https://pypi.org/project/pandas/, pip install pandas)
- Standardbibliotheken: itertools (in Python enthalten)
- Eingabedatei: cleaning\ner_ergebnisse_CLEANED_2410.csv (relativ zum Arbeitsverzeichnis)
- Generierte Dateien: gephi_nodes_w3.csv, gephi_edges_w3.csv
"""

import pandas as pd
from itertools import combinations

# 1. Daten einladen
INPUT_CSV = r"cleaning\ner_ergebnisse_CLEANED.csv"
df = pd.read_csv(INPUT_CSV, encoding="utf-8")

# Label MISC & ORG werden ignoriert
ignored_labels = ['ORG', 'MISC'] 
df = df[~df['Label'].isin(ignored_labels)]

DOC_COL = 'Dokument_ID' 
ENTITY_COL = 'Entität_Normalized'
LABEL_COL = 'Label'

print("1. Berechne Knoten (Nodes) und deren Attribute...")
node_stats = df.groupby(ENTITY_COL).agg(
    Total_Frequency=(ENTITY_COL, 'count'),
    Label=(LABEL_COL, lambda x: x.iloc[0])
).reset_index()

nodes_df = pd.DataFrame({
    'Id': node_stats[ENTITY_COL].astype(str).str.strip(),
    'Label': node_stats[ENTITY_COL].astype(str).str.strip(),
    'Category': node_stats['Label'],
    'Frequency': node_stats['Total_Frequency']
})

print("2. Berechne Kookurrenzen (Edges) basierend auf dem gleichen Dokument...")
doc_groups = df.groupby(DOC_COL)[ENTITY_COL].unique()

edge_counts = {}

for entities in doc_groups:
    if len(entities) > 1:
        for source, target in combinations(sorted(entities), 2):
            pair = (source, target)
            edge_counts[pair] = edge_counts.get(pair, 0) + 1

edges_list = []
for (source, target), weight in edge_counts.items():
    if weight >= 3: # Nur Kookurrenzen ab Gewicht 3
        edges_list.append({
            'Source': str(source).strip(),
            'Target': str(target).strip(),
            'Weight': weight,
            'Type': 'undirected'
        })

edges_df = pd.DataFrame(edges_list)


nodes_df['Id'] = nodes_df['Id'].astype(str).str.strip()
edges_df['Source'] = edges_df['Source'].astype(str).str.strip()
edges_df['Target'] = edges_df['Target'].astype(str).str.strip()


# 3. Dateien für Gephi exportieren
nodes_df.to_csv("gephi_nodes_w3.csv", index=False, encoding="utf-8")
edges_df.to_csv("gephi_edges_w3.csv", index=False, encoding="utf-8")

print(f"Fertig! Exportiert wurden {len(nodes_df)} Knoten und {len(edges_df)} Kanten.")