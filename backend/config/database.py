import os
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse


def postgres_config(url: str) -> dict:
    parsed = urlparse(url)
    if parsed.scheme not in ("postgres", "postgresql") or not parsed.hostname:
        raise RuntimeError("DATABASE_URL must be a PostgreSQL connection URL.")
    query = parse_qs(parsed.query)
    sslmode = query.get("sslmode", ["verify-full"])[0]
    if sslmode != "verify-full":
        raise RuntimeError(
            "PostgreSQL connections require certificate and hostname verification."
        )
    return {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": unquote(parsed.path.lstrip("/")),
        "USER": unquote(parsed.username or ""),
        "PASSWORD": unquote(parsed.password or ""),
        "HOST": parsed.hostname,
        "PORT": parsed.port or 5432,
        "CONN_MAX_AGE": 0,
        "DISABLE_SERVER_SIDE_CURSORS": True,
        "OPTIONS": {
            "sslmode": sslmode,
            "sslrootcert": os.environ.get(
                "DATABASE_SSL_ROOT_CERT",
                str(Path(__file__).parent / "certs" / "supabase.crt"),
            ),
            "connect_timeout": 10,
            "prepare_threshold": None,
        },
    }
