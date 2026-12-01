import os


def need(name: str) -> str:
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(f"Missing environment variable {name}")
    return value


SUPABASE_URL = os.environ.get("SUPABASE_URL", "")            # https://<project>.supabase.co
SUPABASE_SERVICE_KEY = os.environ.get("SUPABASE_SERVICE_KEY", "")  # service_role or sb_secret_ key
SUPABASE_ANON_KEY = os.environ.get("SUPABASE_ANON_KEY", "")        # anon or sb_publishable_ key
PUBLIC_URL = os.environ.get("PUBLIC_URL", "http://localhost:8000")  # this backend, for OAuth callbacks
IG_APP_ID = os.environ.get("IG_APP_ID", "")                  # Instagram app ID (Instagram Login product)
IG_APP_SECRET = os.environ.get("IG_APP_SECRET", "")
TOKEN_KEY = os.environ.get("TOKEN_KEY", "")                  # Fernet key: encrypts Instagram tokens at rest
STATE_SECRET = os.environ.get("STATE_SECRET", "dev-only-change-me")
GRAPH = "https://graph.instagram.com/v24.0"
IG_SCOPES = ",".join([
    "instagram_business_basic",
    "instagram_business_content_publish",
    "instagram_business_manage_comments",
    "instagram_business_manage_messages",
    "instagram_business_manage_insights",
])
