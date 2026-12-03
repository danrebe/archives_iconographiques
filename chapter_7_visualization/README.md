# README Kapitel 7: Visualisierung der Ergebnisse

Dieses Verzeichnis enthält alle Skripte und Daten, die für **Kapitel 7** erstellt und verwendet wurden.
Versionsbeschreibungen und Systemvoraussetzungen finden sich jeweils innerhalb der Skripte. 

## Ordnerstruktur

```text
|   README.md
|
+---code
|       create_edges_nodes.py
|
+---data
|       gephi_edges_w3.csv
|       gephi_nodes_w3.csv
|       LOC_latLong.csv
|
\---visualization
    +---gephi
    |       ego_network_peinture.svg
    |       network_archives_iconographiques.graphml
    |       network_archives_iconographiques.svg
    |
    \---kepler
            map_all_places.png
            map_cluster_places.png
            
```

## Hinweise zu den Ordnern

### `code/`
* **`erstellung_edges_nodes.py`**: Erzeugt aus den bereinigten NER-Ergebnissen (`ner_ergebnisse_CLEANED_2410.csv`) die Knoten- und Kantentabellen für Gephi. Dabei werden die Labels `ORG` und `MISC` ignoriert, die Häufigkeit je normalisierter Entität (`Entität_Normalized`) gezählt und ungerichtete Kookurrenz-Kanten (`Type = undirected`) innerhalb derselben `Dokument_ID` ab einem Gewicht von mindestens 3 (`weight >= 3`) gebildet.

### `data/`
* **`gephi_nodes_w3.csv`**: Exportierte Knotentabelle mit den Spalten `Id`, `Label`, `Category` (ursprüngliches Entitäts-Label) und `Frequency` (Gesamtzahl der Vorkommen im gefilterten Datensatz).
* **`gephi_edges_w3.csv`**: Exportierte Kantentabelle mit den Spalten `Source`, `Target`, `Weight` (Anzahl gemeinsamer Vorkommen in derselben `Dokument_ID`, mindestens `3`) und `Type` (`undirected`).
* **`LOC_latLong.csv`**: Semikolongetrennte Geodatentabelle für die Kartenvisualisierung in Kepler.gl mit den Spalten `ner_geo.Gefundene_Entität` (erkannte Ortsbezeichnung), `latitude` (Breitengrad), `longitude` (Längengrad) und `ner_geo.Dokument_ID` (zugehörige Dokument-ID, z. B. `Dalheim;49.54083;6.25972;doc_00006`).

### `visualization/`
* **`gephi/`**: Netzwerkdatei (`network_archives_iconographiques.graphml`) sowie exportierte Vektorgrafiken (`network_archives_iconographiques.svg`, `ego_network_peinture.svg`) aus Gephi.
* **`kepler/`**: Exportierte Kartenansichten aus Kepler.gl (`map_all_places.png`, `map_cluster_places.png`).