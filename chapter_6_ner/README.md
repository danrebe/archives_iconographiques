# README Kapitel 6: Analyse des Inventars mittels Named Entity Recognition (NER) 

Dieses Verzeichnis enthält alle Skripte und Daten, die für **Kapitel 6** erstellt und verwendet wurden.
Versionsbeschreibungen und Systemvoraussetzungen finden sich jeweils innerhalb der Skripte. 

## Ordnerstruktur

```text
+---cleaning
|       cleaning_ner.py
|       ner_results_cleaned.csv
|
+---code
|       apply_hybrid_ner_pipeline.py
|       compare_ner_libraries.ipynb
|       compare_spacy_pipelines.ipynb
|       weitertrainieren_erstesModell.py
|       zusammenführung_trainingssets.py
|
+---data
|   +---input
|   |       iconographiques_fr.jsonl
|   |
|   \---output
|           extracted_entities_hybrid_geo_mat.csv
|
+---goldstandard
|   |   gold_standard.jsonl
|   |   gold_standard.spacy
|   |
|   \---create_goldstandard
|           ner_gold_standard_annotation.ipynb
|           test_ner_gold_standard_tool.jsonl
|
+---models
|   +---output_model_v1
|   |   +---model-best
|   |   |   |   config.cfg
|   |   |   |   meta.json
|   |   |   |   tokenizer
|   |   |   |
|   |   |   +---ner
|   |   |   |       cfg
|   |   |   |       model
|   |   |   |       moves
|   |   |   |
|   |   |   +---tok2vec
|   |   |   |       cfg
|   |   |   |       model
|   |   |   |
|   |   |   \---vocab
|   |   |           key2row
|   |   |           lookups.bin
|   |   |           strings.json
|   |   |           vectors
|   |   |           vectors.cfg
|   |   |
|   |   \---model-last
|   |       |   config.cfg
|   |       |   meta.json
|   |       |   tokenizer
|   |       |
|   |       +---ner
|   |       |       cfg
|   |       |       model
|   |       |       moves
|   |       |
|   |       +---tok2vec
|   |       |       cfg
|   |       |       model
|   |       |       moves
|   |       |
|   |       \---vocab
|   |               key2row
|   |               lookups.bin
|   |               strings.json
|   |               vectors
|   |               vectors.cfg
|   |
|   \---output_model_v2
|       |   config.cfg
|       |   meta.json
|       |   tokenizer
|       |
|       +---ner
|       |       cfg
|       |       model
|       |       moves
|       |
|       +---tok2vec
|       |       cfg
|       |       model
|       |       moves
|       |
|       \---vocab
|               key2row
|               lookups.bin
|               strings.json
|               vectors
|               vectors.cfg
|
+---thesauri
|       geonames_gazetteer.jsonl
|       thesauri_combined_patterns.jsonl
|       thesaurus_MAT_LOC.jsonl
|
\---train_test
        test_gold.spacy
        train_combined.spacy
        train_gold.spacy
```

## Hinweise zu den Ordnern

### `goldstandard/`
* **`gold_standard.jsonl`** & **`goldstandard.spacy`**: Annotierte Referenzdaten (Goldstandard) im JSONL- und spaCy-Binärformat.
* **`create_gold_standard/ner_gold_standard_annotation.ipynb`**: Notebook zur Erstellung des Goldstandards. Hierbei wurde als Basis eine erste NER durch spaCy mit dem kleinen französischen Standard-Modells genutzt.
* **`create_gold_standard/test_ner_gold_standard_tool.jsonl`**: Beispieldatensatz zur Testung der Funkionalität des Entitäten-Bearbeitungsskripts `ner_gold_standard_annotation.ipynb` mit dem der Goldstandard erstellt worden ist. 

### `train_test/`
* **`train_gold.spacy`** & **`test_gold.spacy`**: Trainings- und Testdatensätze auf Basis des Goldstandards.
* **`train_combined.spacy`**: Erweiterter Trainingsdatensatz für das Weitertrainieren des Modells (siehe **`output_model_v2/`**).

### `thesauri/`
* **`geonames_gazetteer.jsonl`**: GeoNames-Gazetteer (heruntergeladen von https://download.geonames.org/export/dump/ am 06.06.2026)
* **`thesaurus_MAT_LOC.jsonl`**: Domänenspezifischer Thesaurus für Materialien (`MAT`) und Orte (`LOC`). Basieren auf dem GeoNames-Gazetteer und dem Joconde Material-und-Technik-Thesaurus (bereitgestellt durch das MNAHA). `MAT` mit Pattern-Regeln, `LOC` mit alternativen Schreibweisen (aus dem GeoNames-Gazetteer).
* **`thesauri_combined_patterns.jsonl`**: Domänenspezifischer Thesaurus für Materialien (`MAT`), Orte (`LOC`) und Ikonografie (`ICO`). Testung von Pattern-Regeln für den regelbasierten/hybriden Abgleich. Dieser Thesaurus wurde letztlich nicht genutzt, da die Erkennungsleistung der Ikonografie-Entität zu schlecht war. 

### `models/`
* **`output_model_v1/`**: Erster Modellstand mit den Unterordnern `model-best/` und `model-last/` (inkl. `ner/`, `tok2vec/`, `vocab/` und `config.cfg`).
* **`output_model_v2/`**: Zweiter Modellstand, das auf dem ersten Modell basiert und mit weiteren Trainingsdaten weiter trainiert wurde (die Leistung des Modells verschlechterte sich, weshalb es nicht zum Einsatz kam). 

### `code/`
* **`apply_hybrid_ner_pipeline.py`**: Führt die hybride NER-Pipeline auf dem Gesamtdatensatz aus.
* **`compare_ner_libraries.ipynb`**: Vergleich der NER-Libraries spaCy, stanza, flair.
* **`compare_spacy_pipelines.ipynb`**: Vergleicht die verschiedenen spaCy NER-Pipelines.
* **`continue_training_spacy_model.py`**: Setzt das Training ausgehend vom ersten Modellstand fort (Das zweite Modell wurde in der Arbeit nicht genutzt, da es schlechter bei der Evaluation abschnitt als das ursprüngliche Modell (v1))

### `data/`
* **`input/iconographiques_fr.jsonl`**: Eingabedatensatz für die NER-Verarbeitung.
* **`output/extracted_entities_hybrid_geo_mat.csv`**: Ausgabe der hybriden Extraktion mit Entitäten (basierend auf dem `thesaurus_MAT_LOC.jsonl` und dem Modell V1).

### `cleaning/`
* **`cleaning_ner.py`**: Bereinigt und normalisiert die extrahierten NER-Ergebnisse.
* **`ner_results_cleaned.csv`**: Bereinigte Ergebnistabelle nach der Nachbearbeitung.

#### Aufbau der Eingabedatei `iconographiques_fr.jsonl`

Die Datei liegt im **JSONL-Format** (JSON Lines) vor, d. h. jede Zeile entspricht einem eigenständigen JSON-Objekt für einen Katalogeintrag:

```json
{
  "id": "doc_00001",
  "text": "têtes",
  "metadata": {
    "imgName": "LU-MNHA-IN-08-01_002.jpg",
    "negatifPositifNo": "neg000000-pos000001",
    "comment": ";Lapidaire romain :",
    "lang": "fr"
  }
}
```

| Schlüssel | Datentyp | Beschreibung & Beispiel |
| :--- | :--- | :--- |
| `id` | String | Eindeutige Dokument-ID (z. B. `doc_00001`) |
| `text` | String | Zu analysierender Beschreibungstext des Eintrags (z. B. `têtes`, `scène de repas E 4156`) |
| `metadata` | Object | Verschachteltes Objekt mit zusätzlichen Kontext- und Katalogmetadaten |
| `metadata.imgName` | String | Dateiname der zugehörigen Inventar-/Bildseite (z. B. `LU-MNHA-IN-08-01_002.jpg`) |
| `metadata.negatifPositifNo` | String | Kombinierte Negativ- und Positivnummer (z. B. `neg000000-pos000001`) |
| `metadata.comment` | String | Kommentar bzw. Abschnittshinweis aus dem Inventar (z. B. `;Lapidaire romain :`) |
| `metadata.lang` | String | Sprachcode des Textes (hier durchgehend `fr` für Französisch für das Einsprachige spaCy-Sprachmodell) |

#### Codebook für `extrahierte_entitaeten_hybrid_geo_mat.csv`

| # | Spaltenname | Datentyp | Beschreibung & Beispiel |
| :---: | :--- | :--- | :--- |
| 0 | `Dokument_ID` | String | Eindeutige ID des untersuchten Eintrags/Dokuments (z. B. `doc_00005`) |
| 1 | `Gefundene_Entität` | String | Extrahierte Entitätszeichenkette aus dem hybriden NER-Lauf (z. B. `Épone`, `Dalheim`, `pierre`) |
| 2 | `Label` | String | Zugewiesene Entitätskategorie (z. B. `ARCH`, `LOC`, `MAT`) |
| 3 | `Start_Char` | Integer | Start-Zeichenposition der Entität im Ausgangstext (z. B. `0`) |
| 4 | `End_Char` | Integer | End-Zeichenposition der Entität im Ausgangstext (z. B. `6`) |
| 5 | `Text` | String | Vollständiger analysierter Textabschnitt (z. B. `Épone (E4273) et. E 4258`) |
| 6 | `Bildname` | String | Zugehöriger Dateiname der Inventar-/Bildseite (z. B. `LU-MNHA-IN-08-01_002.jpg`) |
| 7 | `NegativPositiv_Nr` | String | Kombinierte Negativ- und Positivnummer (z. B. `neg000000-pos000005`) |
| 8 | `Kommentar` | String | Zusätzlicher Kommentar oder Hinweis aus dem Datensatz (z. B. `;Lapidaire romain :`) |


#### Codebook für `ner_results_CLEANED.csv`
Die Spalte `Kommentar` wurde entfernt, da sie innerhalb der weiteren Untersuchung keine Rolle spielt.

| # | Spaltenname | Datentyp | Beschreibung & Beispiel |
| :---: | :--- | :--- | :--- |
| 0 | `Dokument_ID` | String | Eindeutige ID des untersuchten Eintrags/Dokuments (z. B. `doc_00005`) |
| 1 | `Gefundene_Entität` | String | Roh extrahierte Entitätszeichenkette aus dem NER-Lauf (z. B. `Épone`, `Dalheim`) |
| 2 | `Label` | String | Zugewiesene Entitätskategorie / Label (z. B. `ICO`, `LOC`) |
| 3 | `Start_Char` | Integer | Start-Zeichenposition der Entität im Ausgangstext (z. B. `0`) |
| 4 | `End_Char` | Integer | End-Zeichenposition der Entität im Ausgangstext (z. B. `7`) |
| 5 | `Text` | String | Vollständiger analysierter Textabschnitt (z. B. `Épone (E4273) et. E 4258`) |
| 6 | `Bildname` | String | Zugehöriger Dateiname der Inventar-/Bildseite (z. B. `LU-MNHA-IN-08-01_002.jpg`) |
| 7 | `NegativPositiv_Nr` | String | Kombinierte Negativ- und Positivnummer (z. B. `neg000000-pos000005`) |
| 8 | `Entität_Clean` | String | Bereinigte Form der extrahierten Entität (z. B. `Épone`) |
| 9 | `Entität_Normalized` | String | Normalisierte Form der Entität, z. B. Kleinschreibung / vereinheitlichte Schreibweise (z. B. `epone`, `dalheim`) |