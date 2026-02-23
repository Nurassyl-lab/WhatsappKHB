import json
import numpy as np
from google.cloud import storage
from sentence_transformers import SentenceTransformer
import openai, os
from dotenv import load_dotenv
load_dotenv()

# Set up Google Cloud Storage client
storage_client = storage.Client()
bucket_name = "document_dataset_bucket"  # Your GCS bucket
file_name = "texts.json"  # File containing embeddings and texts

# Load embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")

# Function to download `texts.json` from GCS
def download_texts_from_gcs(bucket_name, file_name):
    bucket = storage_client.bucket(bucket_name)
    blob = bucket.blob(file_name)
    content = blob.download_as_text()
    return json.loads(content)

# Function to find the most similar text
def find_most_similar_text(query, texts_dict):
    # Generate embedding for the query
    query_embedding = model.encode(query)

    # Convert stored keys (embeddings) to NumPy array
    stored_embeddings = np.array([json.loads(key) for key in texts_dict.keys()])

    # Compute cosine similarities
    similarities = np.dot(stored_embeddings, query_embedding) / (
        np.linalg.norm(stored_embeddings, axis=1) * np.linalg.norm(query_embedding)
    )

    # Get the most similar text
    most_similar_idx = np.argmax(similarities)
    most_similar_text = list(texts_dict.values())[most_similar_idx]

    return most_similar_text

# Function to generate response using ChatGPT API
def generate_chatgpt_response(query, context):
    openai.api_key = os.getenv("OPENAI_API_KEY")

    prompt = f"""Привет Ассистент!
    Пожалуйста на вопрос пользователя, напиши ответ.
    Вопрос пользователя: {query}\n\nКонтекст: {context}\n
    Твой вывод должен быть только текстовым ответом.
    Ответ:
    """

    response = openai.ChatCompletion.create(
        model="gpt-4o-mini",
        messages=[{"role": "system", "content": "Ты русскоязычный ассистент. Отвечай на вопросы на русском языке."},
                  {"role": "user", "content": prompt}],
    )
    return response["choices"][0]["message"]["content"]

# Main function to test the RAG pipeline
def test_rag_pipeline(query):
    # Step 1: Download texts.json from GCS
    texts_dict = download_texts_from_gcs(bucket_name, file_name)

    # Step 2: Find the most relevant text
    most_relevant_text = find_most_similar_text(query, texts_dict)

    # Step 3: Feed to ChatGPT
    response = generate_chatgpt_response(query, most_relevant_text)

    # print("\n--- Query ---")
    # print(query)
    # print("\n--- Most Relevant Context ---")
    # print(most_relevant_text)
    # print("\n--- ChatGPT Response ---")
    print(response)

# Run the test with a sample query
test_rag_pipeline("Что на состоявшейся сегодня в Москве пресс-конференции бывший шеф Службы безопасности президента РФ Александр Коржаков заявил на пресс конференции?")
