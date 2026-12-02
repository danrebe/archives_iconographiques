# Das inventarisierte Gedächtnis: Ein Digital-Humanities-Workflow zur automatisierten Erschließung musealer Metadaten am Beispiel des „Catalogue des Photographies“ (1940–1966)

Begleitendes Code- und Daten-Repository zur Masterarbeit im Studiengang **Digital Humanities** an der **Universität Trier**.

* **Autorin:** Rebecca Daniel
* **Hochschule:** Universität Trier
* **Abgabedatum:** 08.12.2026
* **Datengrundlage:** *Catalogue des Photographies* (1940–1966), Inventarbuch des fotografischen Archivs des Musée National d'Archéologie, d'Histoire et d'Art (MNAHA), Luxemburg

---

## Überblick und Forschungsgegenstand

Dieses Repository dokumentiert den gesamten technischen Workflow der Masterarbeit – von der Aufbereitung und Evaluation der Handwritten Text Recognition (HTR) über die regelbasierte Bereinigung typischer Erkennungsfehler („Ditto-Problem“) und die hybride Named Entity Recognition (NER) bis hin zur Netzwerk- und Geovisualisierung der extrahierten Entitäten.

## Abstract

Der *Catalogue des Photographies* bildet den Grundstock des fotografischen Archivs des *Musée national d'archéologie, d'histoire et d'art* (MNAHA) und verzeichnet chronologisch über 900 Seiten hinweg die eingegangenen Fotografien von 1940 bis 1966. Für die Museumsarbeit in Kuratierung, Dokumentation und Restaurierung sind diese Metadaten zwar zentral, lassen sich in der analogen Form aber kaum systematisch durchsuchen oder auswerten.

Diese Masterarbeit entwickelt und evaluiert einen mehrstufigen Digital-Humanities-Workflow zur automatisierten Erschließung des Inventars und legt damit sowohl ein Arbeitsmittel für die Museumsarbeit als auch die Grundlage für eine künftige Datenbank und die langfristige Online-Zugänglichmachung der Bestände. Dazu werden drei Verarbeitungsschritte kombiniert:

1. **Handwritten Text Recognition (HTR):** Überführung des handschriftlichen Inventars in maschinenlesbaren Text und Evaluation der Erkennungsqualität.
2. **Auflösung von Wiederholungszeichen („Ditto-Problem“):** Entwicklung eines eigenen Python-Tools, um implizite Wiederholungszeichen in explizite, strukturierte Metadaten zu überführen.
3. **Named Entity Recognition (NER) & Visualisierung:** Semantische Erschließung der bereinigten Daten mittels einer hybriden NER-Pipeline sowie Netzwerk- und Geovisualisierung zur Unterstützung der Recherche und des Verständnisses der Sammlung.

---

## Repository-Struktur

Die Ordnerstruktur des Repositories spiegelt die empirischen und methodischen Kapitel der schriftlichen Arbeit wider. Detaillierte Beschreibungen der einzelnen Dateien, Skripte und Datenformate finden sich in den jeweiligen Unter-READMEs:

```text
archives_iconographiques/
├── .gitignore
├── LICENSE
├── README.md
├── Kapitel4_Transkription/
│   ├── README.md
│   ├── data_catalogue_des_photographies_redacted.csv
│   ├── metrics_code/
│   └── metrics_data/
├── Kapitel5_DittoTool/
│   ├── README.md
│   ├── ditto-tools/
│   ├── metrics_code/
│   └── metrics_data/
├── Kapitel6_NER/
│   ├── README.md
│   ├── cleaning/
│   ├── code/
│   ├── data/
│   ├── goldstandard/
│   ├── models/
│   ├── thesauri/
│   └── train_test/
└── Kapitel7_Gephi_Viz/
    ├── README.md
    ├── code/
    ├── data/
    └── visualization/
```

### Kapitelübersicht

1. **[`Kapitel4_Transkription/`](./Kapitel4_Transkription/README.md)**<br>
   *Transkription mittels HTR*<br>
   Enthält die vorbereitend bereinigte und aus Datenschutzgründen spaltenreduzierte Gesamttabelle des *Catalogue des Photographies* (`data_catalogue_des_photographies_redacted.csv`, 25.099 Einträge) sowie die Evaluationsskripte und zehn randomisiert ausgewählte Ground-Truth-Seiten zur Berechnung von CER, WER, Precision, Recall und F1-Score.

2. **[`Kapitel5_DittoTool/`](./Kapitel5_DittoTool/README.md)**<br>
   *Weiterverarbeitung des HTR-Outputs („Das Ditto-Problem“)*<br>
   Umfasst die iterativen Python-Skripte (`ditto_tool_V1.py` bis `ditto_tool_V5_5.py`) zur Erkennung und Auflösung falsch transkribierter Unterführungszeichen (Ditto-Zeichen) sowie die zugehörigen Evaluationsskripte und Vergleichsdatensätze.

3. **[`Kapitel6_NER/`](./Kapitel6_NER/README.md)**<br>
   *Analyse des Inventars mittels Named Entity Recognition (NER)*<br>
   Beinhaltet den annotierten Goldstandard, Trainings- und Testsplits, domänenspezifische Thesauri und Gazetteer (GeoNames, Materialien & Techniken), die trainierten spaCy-Modelle (`output_model_v1`, `output_model_v2`), Skripte für den hybriden NER-Ansatz sowie die Nachbearbeitung der extrahierten Entitäten (`ner_ergebnisse_CLEANED.csv`).

4. **[`Kapitel7_Gephi_Viz/`](./Kapitel7_Gephi_Viz/README.md)**<br>
   *Visualisierung der Ergebnisse*<br>
   Enthält das Skript zur Generierung der Kookurrenz-Netzwerkdaten (`erstellung_edges_nodes.py`), die exportierten Knoten- und Kantentabellen (`gephi_nodes_w3.csv`, `gephi_edges_w3.csv`), Geokoordinaten (`LOC_latLong.csv`) sowie die resultierenden Netzwerk- und Kartenvisualisierungen aus Gephi und Kepler.gl.

---

## Workflow und Reproduzierbarkeit

Der Gesamtprozess gliedert sich in vier aufeinander aufbauende Phasen:

1. **HTR-Transkription & Evaluation (`Kapitel4_Transkription`):** Aufbereitung der mit Transkribus erzeugten und in OpenRefine vorbereinigten Inventardaten; Evaluation der Rohtranskription gegen manuell erstellte Ground-Truth-Seiten.
2. **Ditto-Bereinigung (`Kapitel5_DittoTool`):** Automatisierte Korrektur und Auflösung fehlerhafter Ditto-Erkennungen mit anschließender Re-Evaluation (CER/WER und Precision/Recall/F1).
3. **Hybride NER & Normalisierung (`Kapitel6_NER`):** Kombination eines regelbasierten `EntityRuler` (GeoNames-Gazetteer & Material-/Ort-Thesaurus) mit einem auf dem Goldstandard fine-getunten französischen spaCy-Modell, gefolgt von einer Bereinigung und Normalisierung der Entitäten.
4. **Netzwerk- und Geovisualisierung (`Kapitel7_Gephi_Viz`):** Berechnung von Kookurrenz-Netzwerken (Mindestgewicht `weight >= 3`) für Gephi sowie Geokodierung der Ortsentitäten für Kartenvisualisierungen in Kepler.gl.

---

## Systemvoraussetzungen und Installation

Die Skripte wurden unter **Python 3.x** entwickelt. Genaue Hinweise zu benötigten Bibliotheken, Modellen und erwarteten Dateipfaden finden sich jeweils im Kopfbereich der einzelnen Skripte.

Zentrale verwendete Python-Bibliotheken:
* `pandas` (Datenverarbeitung und CSV/JSONL-Handling)
* `spacy` inkl. französischem Sprachmodell `fr_core_news_sm` (NER-Training und Inferenz)
* Standardbibliotheken wie `random`, `itertools`, `json`, `re`, `csv`

Externe Werkzeuge:
* **Transkribus** & **OpenRefine** (Transkription und initiale Datenbereinigung)
* **Gephi** (Netzwerkanalyse und -visualisierung)
* **Kepler.gl** (Geovisualisierung)

---

## Hinweise zu Daten und Datenschutz

Aus Gründen des Persönlichkeitsschutzes wurde der zugrunde liegende Datensatz (`data_catalogue_des_photographies_redacted.csv`) vor der Veröffentlichung in seiner Spaltenanzahl reduziert, sodass keine personenbezogenen Daten mehr enthalten sind.

---

## Lizenz und Zitierhinweis

* **Programmcode & Skripte (`.py`, `.ipynb`):** [GNU General Public License v3.0 (GPLv3)](https://www.gnu.org/licenses/gpl-3.0.html) (siehe [`LICENSE`](./LICENSE)).
* **Datensätze, Thesauri, Modelle & Visualisierungen (`.csv`, `.jsonl`, `.spacy`, `.graphml`, `.svg`, `.png`):** [Creative Commons Namensnennung – Weitergabe unter gleichen Bedingungen 4.0 International (CC BY-SA 4.0)](https://creativecommons.org/licenses/by-sa/4.0/).

**Zitiervorschlag:**
> Daniel, Rebecca (2026): Das inventarisierte Gedächtnis: Ein Digital-Humanities-Workflow zur automatisierten Erschließung musealer Metadaten am Beispiel des „Catalogue des Photographies“ (1940–1966). Begleitendes Code- und Daten-Repository zur Masterarbeit, Universität Trier. URL: https://github.com/danrebe/archives_iconographiques/
