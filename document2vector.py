"""
Your documents have to be in one folder and split into different files.
Read the docs into string, write them into list, where each entry is a document.
Embedd the documents using SentenceTransformer.
This code works with 
- PDF
"""

import fitz
import os, sys
from sentence_transformers import SentenceTransformer
import numpy as np
import json

def embed_documents(documents):
    model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
    embeddings = [model.encode(doc).tolist() for doc in documents]
    return embeddings

if __name__ == "__main__":
    # path = "/home/raksa_bb/datasets/lenta_ru_news/pdfs/"
    path = "./synthetic_dataset_russian_accounting/"
    files = os.listdir(path)
    documents = []

    for file in files:
        path2file = os.path.join(path, file)
        doc = fitz.open(path2file)
        text = ""
        for page in doc:
            text += page.get_text("text") + "\n"
        documents.append(text)

    embeddings = embed_documents(documents)
    print(len(embeddings), 'Total documents')
    print(len(embeddings[0]), 'Embedding dimension')

    # Save embeddings to a file
    # np.save("produced_files/embeddings.npy", embeddings)

    # Save text to a file json where keys is the embedding index and values is the text
    # first wrap it into dictionary
    text_dict = {str(embeddings[i]): documents[i] for i in range(len(documents))}
    with open("produced_files/texts.json", "w", encoding="utf-8") as f:
        json.dump(text_dict, f, ensure_ascii=False)

