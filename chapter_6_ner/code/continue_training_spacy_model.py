"""
===============================================================================
SKRIPT ZUM WEITERTRAINIEREN DES NER-MODELLS (FINE-TUNING V2)
===============================================================================
KONTEXT:    Code zugehörig zur Masterarbeit "Das inventarisierte Gedächtnis: Ein Digital-Humanities-Workflow zur automatisierten Erschließung musealer Metadaten am Beispiel des „Catalogue des Photographies“ (1940–1966)" (Digital Humanities, Universität Trier)
AUTORIN:    Rebecca Daniel

BESCHREIBUNG:
Dieses Skript setzt das Training eines bestehenden spaCy-NER-Modells fort (`./output_model_v1/model-best`) und trainiert es über 10 Epochen auf den kombinierten Trainingsdaten (`train_combined.spacy`) weiter. Das Ergebnis wird unter `./output_model_v2` gespeichert.

SYSTEMVORAUSSETZUNGEN & DATEIEN:
- Python 3.x (entwickelt und getestet unter Python 3.12)
- Installation von spacy (https://pypi.org/project/spacy/, pip install spacy)
- Standardbibliotheken: random (in Python enthalten)
- Eingabemodell: ./output_model_v1/model-best (chapter_6_ner/models/output_model_v1/model-best)
- Trainingsdatensatz: train_combined.spacy (im Arbeitsverzeichnis; chapter_6_ner/train_test/train_combined.spacy)
- Generiertes Modell: ./output_model_v2 
"""

import spacy
from spacy.training import Example
from spacy.tokens import DocBin
import random

# 1. Das bisherige beste Modell laden
nlp = spacy.load("./output_model_v1/model-best")

# 2. Kombinierte Trainingsdaten mit neuen Daten laden 
db_combined = DocBin().from_disk("train_combined.spacy")
train_docs = list(db_combined.get_docs(nlp.vocab))

# 3. Erstellung der Example-Objekte aus den Doc-Objekten:
examples = []
for doc in train_docs:
    pred_doc = nlp(doc.text) 
    example = Example(pred_doc, doc)
    examples.append(example)

# 4. Optimizer für das Weitertrainieren
optimizer = nlp.resume_training()
#optimizer.learn_rate = 1e-5 #Parameteranpassung hat keine positive Veränderung gebracht

# 5. Trainingsschleife (10 Epochen)
print("Starte Weiter-Training (Fine-Tuning v2)...")
for epoch in range(10):
    random.shuffle(examples)
    losses = {}
    
    batches = spacy.util.minibatch(examples, size=spacy.util.compounding(4.0, 32.0, 1.001))
    for batch in batches:
        nlp.update(batch, drop=0.5, losses=losses, sgd=optimizer) #Standard drop=0.2; Werte von 0.4 oder 0.6 verschlechtern Ergebnis wieder 
        
    print(f"Epoche {epoch+1} - Verluste: {losses}")

# 6. Modell speichern
nlp.to_disk("./output_model_v2")
print("Modell erfolgreich unter './output_model_v2' gespeichert!")