import os
import numpy as np
from sentence_transformers import SentenceTransformer
import json

def load_and_embed_texts(folder_path, model_name="all-roberta-large-v1", output_embedding_file="embeddings.npy", output_mapping_file="file_mapping.json"):
    # Load model
    model = SentenceTransformer(model_name)
    
    # Get sorted list of files based on numerical order
    files = sorted([f for f in os.listdir(folder_path) if f.endswith(".txt")], key=lambda x: int(os.path.splitext(x)[0]))
    
    embeddings = []
    file_mapping = {}
    
    for index, filename in enumerate(files):
        file_path = os.path.join(folder_path, filename)
        
        with open(file_path, "r", encoding="utf-8") as f:
            text = f.read()
        
        # Generate embedding
        embedding = model.encode(text)
        embeddings.append(embedding)
        
        # Store index-to-file mapping
        file_mapping[index] = filename
    
    # Save embeddings as .npy
    np.save(output_embedding_file, np.array(embeddings))
    
    # Save file mapping as JSON
    with open(output_mapping_file, "w", encoding="utf-8") as f:
        json.dump(file_mapping, f, indent=4)
    
    print(f"Embeddings saved to {output_embedding_file}")
    print(f"File mapping saved to {output_mapping_file}")

if __name__ == "__main__":
    load_and_embed_texts("saved/")
