"""Exchange a one-use sign-in ticket for a revocable, HttpOnly browser session."""
import hashlib
import secrets
import time
from starlette.responses import Response
from database.connection import get_db_session
from models.user import BrowserSession, User
import models.profile

COOKIE = "ironpulse_sid"
LIFETIME = 365 * 86400


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def issue(db, uid, pending=True):
    token = secrets.token_urlsafe(32)
    now = int(time.time())
    db.query(BrowserSession).filter(BrowserSession.expires <= now).delete()
    db.add(BrowserSession(digest=digest(token), user_id=uid, pending=pending,
                          expires=now + (60 if pending else LIFETIME)))
    db.flush()
    return token


def resolve(db, token):
    if not token or len(token) != 43:
        return None
    return (db.query(User).join(BrowserSession, BrowserSession.user_id == User.id)
            .filter(BrowserSession.digest == digest(token), BrowserSession.pending.is_(False),
                    BrowserSession.expires > int(time.time()), User.is_active.is_(True)).first())


def revoke(db, token):
    if token:
        db.query(BrowserSession).filter_by(digest=digest(token)).delete()


async def exchange(request):
    # The custom header prevents cross-site forms from submitting a login.
    if request.headers.get("sec-fetch-site", "same-origin") != "same-origin":
        return Response(status_code=403)
    origin = request.headers.get("origin")
    if origin and origin != f"{request.url.scheme}://{request.url.netloc}":
        return Response(status_code=403)
    ticket = request.headers.get("x-iron-ticket", "")
    secure = request.url.scheme == "https"
    if not secure and request.url.hostname not in {"localhost", "127.0.0.1", "::1"}:
        return Response(status_code=403)
    response = Response(status_code=204, headers={"Cache-Control": "no-store"})
    if ticket == "logout":
        response.delete_cookie(COOKIE, path="/", httponly=True, secure=secure, samesite="lax")
        return response
    if len(ticket) != 43:
        return Response(status_code=403)
    with get_db_session() as db:
        query = db.query(BrowserSession).filter_by(digest=digest(ticket), pending=True).filter(
            BrowserSession.expires > int(time.time()))
        if query.update({BrowserSession.pending: False, BrowserSession.expires: int(time.time()) + LIFETIME}, synchronize_session=False) != 1:
            return Response(status_code=403)
        old_token = request.cookies.get(COOKIE)
        if old_token != ticket:
            revoke(db, old_token)
        token = ticket
    response.set_cookie(COOKIE, token, max_age=LIFETIME, path="/", httponly=True,
                        secure=secure, samesite="lax")
    return response
