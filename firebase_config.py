import firebase_admin
from firebase_admin import credentials, firestore

# The service account key file must be in the same directory as this script.
# IMPORTANT: Never commit this file to a public repository.
try:
    cred = credentials.Certificate("serviceAccountKey.json")
    firebase_admin.initialize_app(cred)
    print("Firebase Admin SDK initialized successfully.")
except Exception as e:
    print(f"Failed to initialize Firebase Admin SDK: {e}")
    # Exit or handle the error gracefully if the service key is missing.

# Initialize Firestore client
db = firestore.client()
