from fastapi import Request, HTTPException, Security, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from supabase import create_client, Client
from apps.api.core.config import settings

security = HTTPBearer()

def get_supabase_client() -> Client:
    return create_client(settings.supabase_url, settings.supabase_key)

async def get_current_user(
    request: Request,
    token: HTTPAuthorizationCredentials = Security(security),
    supabase: Client = Depends(get_supabase_client)
):
    """
    Validates the Supabase JWT token and returns the user object.
    """
    try:
        # Supabase client automatically validates the JWT when calling get_user
        user_response = supabase.auth.get_user(token.credentials)
        if not user_response or not user_response.user:
            raise HTTPException(
                status_code=401,
                detail="Invalid or expired authentication token"
            )
        
        # Inject user into request state for later use
        request.state.user = user_response.user
        return user_response.user
        
    except Exception as e:
        raise HTTPException(
            status_code=401,
            detail=f"Could not validate credentials: {str(e)}"
        )
