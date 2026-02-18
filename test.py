from pymongo import MongoClient
import os
from dotenv import load_dotenv

load_dotenv()

uri = os.getenv('MONGODB_URI')
print(f"Your URI: {uri}")
print()

try:
    client = MongoClient(uri, serverSelectionTimeoutMS=5000)
    client.admin.command('ping')
    print("✅ SUCCESS! Connected to MongoDB!")
    print(f"Databases: {client.list_database_names()}")
except Exception as e:
    print(f"❌ ERROR: {e}")