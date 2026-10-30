import pandas as pd
from itertools import combinations

# 1. Daten einladen
INPUT_CSV = r"cleaning\ner_ergebnisse_CLEANED_2410.csv"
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