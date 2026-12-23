import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from app.config import settings
from app.exceptions import UnauthorizedException


def auth_request(path, data=None, token=None):
    headers = {"apikey": settings.SUPABASE_PUBLISHABLE_KEY, "Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = Request(
        f"{settings.SUPABASE_URL}/auth/v1/{path}",
        data=json.dumps(data).encode() if data is not None else None,
        headers=headers,
    )
    try:
        with urlopen(request, timeout=10) as response:
            body = response.read()
            return json.loads(body) if body else {}
    except (HTTPError, URLError, TimeoutError):
        raise UnauthorizedException("Supabase authentication failed") from None
