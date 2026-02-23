import os, io, sys
import json
import numpy as np
from fastapi import FastAPI, Request, Form
from fastapi.responses import Response
from twilio.twiml.messaging_response import MessagingResponse
from google.cloud import storage
from sentence_transformers import SentenceTransformer
import openai

# Initialize FastAPI app
app = FastAPI()
# Do not set `GOOGLE_APPLICATION_CREDENTIALS` in source; configure your environment or ADC.
# os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "/path/to/credentials.json"

# Twilio and OpenAI credentials must come from environment variables
TWILIO_WHATSAPP_NUMBER = os.getenv("TWILIO_WHATSAPP_NUMBER")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

# Google Cloud Storage settings
GCS_BUCKET = "document_dataset_bucket"
GCS_DIC = "texts.json"
GCS_EMBEDDINGS = "embeddings.npy"
GCS_FILEMAPPING = "file_mapping.json"

# Initialize services
storage_client = storage.Client()
model = SentenceTransformer("all-roberta-large-v1")

def download_json_from_gcs(bucket_name, file_name):
    bucket = storage_client.bucket(bucket_name)
    blob = bucket.blob(file_name)
    content = blob.download_as_text()
    return json.loads(content)

def download_npy_from_gcs(bucket_name, file_name):
    storage_client = storage.Client()
    bucket = storage_client.bucket(bucket_name)
    blob = bucket.blob(file_name)
    
    # Download the file as bytes
    content = blob.download_as_bytes()
    
    # Load it as a NumPy array using a file-like object
    npy_data = np.load(io.BytesIO(content), allow_pickle=True)
    
    return npy_data

def download_txt_from_gcs(bucket_name, file_name):
    bucket = storage_client.bucket(bucket_name)
    blob = bucket.blob(os.path.join("saved", file_name))
    content = blob.download_as_text()
    return content

# returns top k most similar texts
def find_most_similar_text(query, embeddings, file_mapping, k=3, model_name="all-roberta-large-v1", folder_path="saved/"):
    # Load model
    model = SentenceTransformer(model_name)
    
    # Generate embedding for the query
    query_embedding = model.encode(query)
    
    # Compute cosine similarities
    similarities = np.dot(embeddings, query_embedding) / (
        np.linalg.norm(embeddings, axis=1) * np.linalg.norm(query_embedding)
    )
    
    # Get top k most similar indices
    top_k_indices = np.argsort(similarities)[-k:][::-1]
    
    # Retrieve corresponding filenames
    top_k_files = [file_mapping[str(idx)] for idx in top_k_indices]
    
    return top_k_files

# Function to generate response using ChatGPT API
def generate_chatgpt_response(query, context):
    if not OPENAI_API_KEY:
        raise EnvironmentError("OPENAI_API_KEY is not set in environment")
    openai.api_key = OPENAI_API_KEY

    prompt = f"""Привет Ассистент!
    Пожалуйста на вопрос пользователя, напиши ответ.
    Вопрос пользователя: {query}\n\nКонтекст: {context}\n
    Твой вывод должен быть только текстовым ответом.
    Ответ:
    """

    response = openai.ChatCompletion.create(
        model=OPENAI_MODEL,
        messages=[{"role": "system", "content": "Ты русскоязычный ассистент. Отвечай на вопросы на русском языке."},
                  {"role": "user", "content": prompt}],
    )
    return response["choices"][0]["message"]["content"]

# WhatsApp webhook endpoint
@app.post("/whatsapp")
async def whatsapp_reply(request: Request):
    form_data = await request.form()
    user_message = form_data.get("Body")

    # Step 1: Load embeddings
    # texts_dict = download_texts_from_gcs(GCS_BUCKET, GCS_FILE) 
    file_embedding = download_npy_from_gcs(GCS_BUCKET, GCS_EMBEDDINGS)
    file_mapping = download_json_from_gcs(GCS_BUCKET, GCS_FILEMAPPING)

    # Step 2: Find relevant context
    # relevant_text = find_most_similar_text(user_message, texts_dict)
    relevant_files = find_most_similar_text(user_message, embeddings=file_embedding, file_mapping=file_mapping)

    # print(f"Relevant files: {relevant_files}")
    # print("\n=============================================")

    relevant_text = ""
    # use download_txt_from_gcs to get the text from a folder saved
    for file in relevant_files:
        relevant_text += download_txt_from_gcs(GCS_BUCKET, file) + "\n\n"

    # Step 3: Get response from ChatGPT
    bot_response = generate_chatgpt_response(user_message, relevant_text)

    # Step 4: Send response to WhatsApp
    response = MessagingResponse()
    response.message(bot_response)
    # return str(response)
    return Response(content=str(response), media_type="application/xml")
