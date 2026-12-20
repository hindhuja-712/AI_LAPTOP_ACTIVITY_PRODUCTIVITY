
import os
from dotenv import load_dotenv
from supabase import create_client

load_dotenv()

url = os.getenv("SUPABASE_URL")
key = os.getenv("SUPABASE_KEY")

if not url or not key:
    raise ValueError("Missing Supabase credentials!")

supabase = create_client(url, key)

try:
    response = supabase.table("sessions").select("*").limit(1).execute()
    print("Supabase connection successful!")
    print("Sessions table is accessible.")

except Exception as e:
    print("Connection failed:", e)
