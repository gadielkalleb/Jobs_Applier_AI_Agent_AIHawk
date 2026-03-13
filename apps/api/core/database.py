from supabase import create_client, Client
from apps.api.core.config import settings

def get_supabase_client() -> Client:
    """
    Creates and returns a Supabase client instance using the credentials
    loaded from the environment variables.
    """
    if not settings.supabase_url or not settings.supabase_key:
        raise ValueError("Supabase URL and Key must be set in environment variables.")
    
    supabase: Client = create_client(settings.supabase_url, settings.supabase_key)
    return supabase
