# README Kapitel 4: Transkription mittels HTR 

Dieses Verzeichnis enthält alle Skripte und Daten, die für **Kapitel 4** erstellt und verwendet wurden.
Versionsbeschreibungen und Systemvoraussetzungen finden sich jeweils innerhalb der Skripte. 

## Ordnerstruktur

```text
|   data_catalogue_des_photographies_redacted.csv
|   README.md
|
+---metrics_code
|       calculate_cer_wer.py
|       calculate_f1_precision_recall_global.py
|
\---metrics_data
    +---csvs
    |       027-cleaned.csv
    |       027_gt.csv
    |       027_roh.csv
    |       182-cleaned.csv
    |       182_gt.csv
    |       182_roh.csv
    |       360-cleaned.csv
    |       360_gt.csv
    |       360_roh.csv
    |       451-cleaned.csv
    |       451_gt.csv
    |       451_roh.csv
    |       574-cleaned.csv
    |       574_gt.csv
    |       574_roh.csv
    |       611-cleaned.csv
    |       611_gt.csv
    |       611_roh.csv
    |       735-cleaned.csv
    |       735_gt.csv
    |       735_roh.csv
    |       906-cleaned.csv
    |       906_gt.csv
    |       906_roh.csv
    |       910-cleaned.csv
    |       910_gt.csv
    |       910_roh.csv
    |       933-cleaned.csv
    |       933_gt.csv
    |       933_roh.csv
    |
    \---jsons
        +---pp_gt
        |       027.json
        |       182.json
        |       360.json
        |       451.json
        |       574.json
        |       611.json
        |       735.json
        |       906.json
        |       910.json
        |       933.json
        |
        \---raw_gt
                027.json
                182.json
                360.json
                451.json
                574.json
                611.json
                735.json
                906.json
                910.json
                933.json
```

## Datensatz "Catalogue des Photographies" 

Erstellerin:        Daniel, Rebecca
Erstellungsdatum:   21.08.2026
Dateiname:          data_catalogue_des_photographies_redacted.csv

***
### Allgemeine Information
Diese Daten sind eine reduzierte Version der transkribierten Daten des Catalogue des Photographies, dem Inventarbuch des fotografischen Archives des MNAHA von 1940 bis 1966. Die Daten wurden im laufe eines Praktikums und einer anschließenden Masterarbeit mit dem Titel ""Das inventarisierte Gedächtnis: Ein Digital-Humanities-Workflow zur automatisierten Erschließung musealer Metadaten am Beispiel des „Catalogue des Photographies“ (1940–1966)" erstellt.

Es handelt sich um eine vorbereitend bereinigte Version der mit Transkribus erstellten Transkription der Daten, die bereits manuell mit OpenRefine angepasst wurde. Hierbei wurden wiederkehrende HTR-Fehler bereinigt. Das Inventar wurde in seiner Spaltenanzahl reduziert, um Persönlichkeitsrechte zu wahren.

### Codebook für das Datenset "Catalogue des Photographies"
| # | Spaltenname | Non-Null | Datentyp | Beschreibung                                         |
------------------------------------------------------------------------------------
| 0 | "imgName"   | 25064 | String   | Dateiname der Bilddatei                                 |
| 1 | "negatif"   | 8667  | String   | Negativ-Fotonummer                                      |
| 2 | "positif"   | 24238 | String   | Positiv-Fotonummer                                      |
| 3 | "sujet"     | 20555 | String   | Beschreibung des Bildinhalts                            |
| 4 | "titre"     | 14146 | String   | ursprünglich aus sujet-Spalte extrahierte Überschriften |

RangeIndex: 25099 entries, 0 to 25098

## Hinweise zu den Evaluationsdaten (`metrics_data/`)
Es handelt sich hierbei um zehn randomisiert gewählte Seiten des Inventars für die eine manuelle Groundtruth (GT) erstellt worden ist. 

### CSVs 
Werden benötigt für die Berechnung von Precision, Recall und F1-Score. Skript und Dateien sollten bei Nutzung im gleichen Verzeichnis liegen. 

* **`roh` (`[ID]_roh.csv`)**: Unbereinigte Transkription.
* **`gt` (`[ID]_gt.csv`, `raw_gt/`, `pp_gt/`)**: Ground Truth (Referenzdaten zur Bewertung der Ergebnisse).
* **`cleaned` (`[ID]-cleaned.csv`)**: Nachbearbeitete Version in der falsch erkannte Ditto-Zeichen überarbeitet wurden.

### JSONs
Werden benötigt für die Berechnung von WER und CER. Skript und Dateien sollten bei Nutzung im gleichen Verzeichnis liegen.
Aufbau der Dateien: 

```text
{
    "page_id": "ID der Inventarsseite",
    "column_names": {   
        "ocr": [],
        "ground_truth": []
    }
    "cells": [
        {
            "cell_id": "R0C0",
            "row_index": 0,
            "col_index": 0,
            "ocr_text": "Erkannter Text",
            "ground_truth": "Tatsächlicher Text"
        }
    ]
}

```
* **Ordner `raw_gt`**: Die einzelnen Dateien enthalten Rohdaten und GT. 
* **Ordner `pp_gt`**: Die einzelnen Dateien enthalten GT sowie post-processed HTR, bei der die falsch erkannten Dittos überarbeitet wurden.

