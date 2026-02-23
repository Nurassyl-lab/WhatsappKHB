from google.cloud import storage

def list_files(bucket_name):
    storage_client = storage.Client()

    bucket = storage_client.get_bucket(bucket_name)

    blobs = storage_client.list_blobs(bucket_name)

    # download a file names texts.json
    blob = bucket.blob('texts.json')
    blob.download_to_filename('texts.json')


if __name__ == '__main__':
    bucket_name = 'document_dataset_bucket'  # Replace with your bucket name
    list_files(bucket_name)
