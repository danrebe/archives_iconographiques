from spacy.tokens import DocBin
import spacy

nlp = spacy.blank("fr")

# 1. Altes Trainingsset laden
db_old = DocBin().from_disk("train_gold.spacy")
docs_old = list(db_old.get_docs(nlp.vocab))

# 2. Neues Zusatz-Set laden
db_new = DocBin().from_disk("train_additional.spacy")
docs_new = list(db_new.get_docs(nlp.vocab))

# 3. Beide Sets kombinieren
db_combined = DocBin()
for doc in docs_old + docs_new:
    db_combined.add(doc)

# 4. Als kombiniertes Trainingsset speichern
db_combined.to_disk("train_combined_neu.spacy")
print(f"Gesamtanzahl Dokumente im neuen Training: {len(db_combined)}")