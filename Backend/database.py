
from supabase import create_client
from config import Config


def get_database_connection(access_token=None):

    if not Config.SUPABASE_URL or not Config.SUPABASE_KEY:
        raise ValueError("Supabase credentials are missing.")

    supabase = create_client(
        Config.SUPABASE_URL,
        Config.SUPABASE_KEY
    )

    if access_token:
        supabase.postgrest.auth(access_token)

    return supabase
