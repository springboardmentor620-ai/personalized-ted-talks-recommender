"""Optional Firebase ID-token guard. Keep disabled for the existing localhost frontend."""
import os
from threading import Lock
from fastapi import HTTPException, Request
from starlette.concurrency import run_in_threadpool

_lock=Lock()


def _verify(token):
    import firebase_admin
    from firebase_admin import auth
    with _lock:
        try: app=firebase_admin.get_app()
        except ValueError: app=firebase_admin.initialize_app()
    return auth.verify_id_token(token, app=app, check_revoked=True)


async def enforce_user(request: Request):
    if os.getenv('TED_REQUIRE_AUTH','0') != '1' or not request.url.path.startswith('/agent/'):
        return
    value=request.headers.get('Authorization','')
    if not value.startswith('Bearer ') or not value[7:].strip():
        raise HTTPException(status_code=401,detail='Firebase ID token required')
    try:
        claims=await run_in_threadpool(_verify,value[7:].strip())
    except ImportError:
        raise HTTPException(status_code=503,detail='Firebase Admin SDK not configured')
    except Exception:
        raise HTTPException(status_code=401,detail='Invalid or expired Firebase ID token')
    user_id=request.path_params.get('user_id')
    if request.method in {'POST','PUT','PATCH','DELETE'} and user_id is None:
        try: body=await request.json()
        except Exception: raise HTTPException(status_code=400,detail='Invalid request body')
        user_id=body.get('user_id') if isinstance(body,dict) else None
    if not user_id or claims.get('uid')!=user_id:
        raise HTTPException(status_code=403,detail='User ID does not match the authenticated user')
