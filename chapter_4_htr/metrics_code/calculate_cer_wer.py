'''
===============================================================================
Skript für die Berechnung von Word Error Rate (WER) und Character Error Rate (CER)
================================================================================

Dieses Skript liest JSON-Dateien ein, die einmal die Ergebnisse von OCR-Texterkennung und deren Goldstandard (Ground Truth) sowie eine bereinigte Version der Texte (in der falsch erkannte Dittos bereinigt wurden) und Ground Truth enthalten, und berechnet daraus die Fehlerraten WER und CER mithilfe der Python-Bibliothek jiwer (https://pypi.org/project/jiwer/).

Voraussetzungen:
- Python 3.x (entwickelt und getestet unter Python 3.12)
- Installation von jiwer (pip install jiwer)
- JSON-Dateien müssen im gleichen Ordner wie dieses Skript liegen

Erklärung zu den JSON-Dateien:
Die JSONs wurden aus den ebenfalls im Github vorhandenen CSV-Dateien mit dem folgenden Schema generiert:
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

'''


import os
import json
from jiwer import wer, cer

def load_data_from_local_folder():
    '''
    Läd JSON-Dateien aus dem aktuellen Ordner, sortiert Textzeilen nach Zeilen und Spalten und berechnet WER/CER pro Seite und global 
    
    '''
    all_ocr_transcripts = []
    all_gt_transcripts = []
    page_metrics = {}

    # Pfad des aktuellen Skripts ermitteln, um Dateien im selben Ordner zu finden 
    current_folder = os.path.dirname(os.path.abspath(__file__))
    
    print(f"Skript-Ordner: {current_folder}")
    
    files = sorted(os.listdir(current_folder))
    json_files = [f for f in files if f.lower().endswith('.json')]
    
    print(f"Insgesamt {len(json_files)} JSON-Dateien im Ordner gefunden.")
    
    if not json_files:
        print("Keine JSON-Dateien im selben Ordner wie das Skript gefunden.")
        return all_gt_transcripts, all_ocr_transcripts, page_metrics

    for filename in json_files:
        file_path = os.path.join(current_folder, filename)
        print(f"Lese Datei: {filename}...")
        
        with open(file_path, 'r', encoding='utf-8') as f:
            try:
                data = json.load(f)
            except json.JSONDecodeError:
                print(f"  -> Fehler: {filename} ist kein gültiges JSON! Überspringe...")
                continue
        
        # Fallback: Dateiname nutzen, wenn 'page_id' nicht im JSON definiert ist
        page_id = data.get("page_id", filename)
        
        # Einhaltung der Lesereihenfolge: Zellen nach Zeilen- und Spaltenindex sortieren 
        sorted_cells = sorted(
            data.get("cells", []),
            key=lambda x: (x.get("row_index", 0), x.get("col_index", 0))
        )
        
        page_ocr = []
        page_gt = []
        
        for cell in sorted_cells:
            ocr_text = cell.get("ocr_text", "")
            gt_text = cell.get("ground_truth", "")
            
            # None-Werte abfangen und in Strings konvertieren
            ocr_text = str(ocr_text).strip() if ocr_text is not None else ""
            gt_text = str(gt_text).strip() if gt_text is not None else ""

            # Leere Paare ignorieren
            if not ocr_text and not gt_text:
                continue
                
            page_ocr.append(ocr_text)
            page_gt.append(gt_text)

        # Metriken für die einzelnen Seiten berechnen    
        if page_gt:
            page_ocr_flat = " ".join(page_ocr)
            page_gt_flat = " ".join(page_gt)
            
            all_ocr_transcripts.extend(page_ocr)
            all_gt_transcripts.extend(page_gt)
            
            page_metrics[page_id] = {
                "WER": wer(page_gt_flat, page_ocr_flat),
                "CER": cer(page_gt_flat, page_ocr_flat)
            }
            
    print("\n--- Verarbeitung abgeschlossen ---\n")
    return all_gt_transcripts, all_ocr_transcripts, page_metrics

# --- AUSFÜHRUNG & AUSGABE ---
if __name__ == "__main__":
    gt_list, ocr_list, per_page_results = load_data_from_local_folder()

    if gt_list and ocr_list:
        global_gt = " ".join(gt_list)
        global_ocr = " ".join(ocr_list)

        global_wer = wer(global_gt, global_ocr)
        global_cer = cer(global_gt, global_ocr)

        print("=== GLOBALE ERGEBNISSE ===")
        print(f"Globale WER: {global_wer * 100:.2f}%")
        print(f"Globale CER: {global_cer * 100:.2f}%\n")

        print("=== ERGEBNISSE PRO SEITE ===")
        for page, metrics in per_page_results.items():
            print(f"Seite {page} -> WER: {metrics['WER']*100:.2f}% | CER: {metrics['CER']*100:.2f}%")
    else:
        print("[Fehler] Es konnten keine Textdaten für die Berechnung extrahiert werden.")