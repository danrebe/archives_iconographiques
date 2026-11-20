# README Kapitel 5: Weiterverarbeitung des HTR-Outputs („Das Ditto-Problem“)

Dieses Verzeichnis enthält alle Skripte und Daten, die für **Kapitel 5** erstellt und verwendet wurden.
Versionsbeschreibungen und Systemvoraussetzungen finden sich jeweils innerhalb der Skripte. 

## Ordnerstruktur

```text
|   README.md
|
+---ditto-tools
|       ditto_tool_V1.py
|       ditto_tool_V2.py
|       ditto_tool_V3.py
|       ditto_tool_V4.py
|       ditto_tool_V5_1.py
|       ditto_tool_V5_2.py
|       ditto_tool_V5_3.py
|       ditto_tool_V5_4.py
|       ditto_tool_V5_5.py
|
+---metrics_code
|       calculate_cer_wer.py
|       calculate_f1_precision_recall_global.py
|
\---metrics_data
    +---csvs
    |       [ID]_roh.csv, [ID]_gt.csv, [ID]-cleaned.csv
    |
    \---jsons
        +---pp_gt/
        |
        \---raw_gt/
