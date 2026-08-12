from supabase import create_client
from config import SUPABASE_URL, SUPABASE_KEY

# Shared Supabase client
_sb = None


def get_db():
    global _sb
    if _sb is None:
        _sb = create_client(SUPABASE_URL, SUPABASE_KEY)
    return _sb


def _error_text(e):
    """Turn a Supabase/PostgREST exception into a clear, readable message."""
    raw = getattr(e, "message", None)
    if isinstance(raw, dict):
        text = raw.get("message") or str(raw)
        code = raw.get("code") or ""
        hint = raw.get("hint")
        out = f"{text}" + (f" (code: {code})" if code else "")
        if hint:
            out += f" | hint: {hint}"
        # PostgREST's schema cache can be stale after a schema change.
        if code == "PGRST204":
            out += (
                " The PostgREST schema cache is out of date. "
                "Fix: in the Supabase SQL editor run: NOTIFY pgrst, 'reload schema'; "
                "(or wait for the automatic cache reload)."
            )
        return out
    return str(raw or e)


def run(query):
    """Run a query and return (data, error).

    data is the response data on success (or None if empty),
    error is a readable message string on failure, otherwise None.
    """
    try:
        result = query.execute()
        return (result.data if result else None), None
    except Exception as e:
        return None, _error_text(e)
