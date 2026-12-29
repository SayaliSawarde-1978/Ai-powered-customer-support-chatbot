
from supabase import create_client
from config import Config


def get_database_connection():

    if not Config.SUPABASE_URL or not Config.SUPABASE_SERVICE_ROLE_KEY:
        raise ValueError("Supabase credentials are missing.")

    supabase = create_client(
        Config.SUPABASE_URL,
        Config.SUPABASE_SERVICE_ROLE_KEY
    )

    return supabase
