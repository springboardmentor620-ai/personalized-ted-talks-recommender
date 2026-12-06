"""Catalog filtering and official TED thumbnail metadata (no video downloads)."""
import json
import re
import threading
import time
from collections import OrderedDict
from html.parser import HTMLParser
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, build_opener, HTTPRedirectHandler

import pandas as pd
from fastapi import APIRouter, Query, HTTPException

FIELDS = ('title','speaker_name','about_talk','about_speaker','Link','link','categories','tags','views','duration','posted_date','thumbnail','thumbnail_url','image','image_url')
SORTS = {'popular', 'least_viewed', 'newest', 'oldest', 'shortest', 'longest', 'title'}

def number(value):
    match = re.fullmatch(r'\s*(\d+(?:\.\d+)?)\s*([kmb]?)\s*', str(value).replace(',', ''), re.I)
    if not match: return float('nan')
    return float(match[1]) * {'':1,'k':1000,'m':1000000,'b':1000000000}[match[2].lower()]

def duration(value):
    text = str(value).strip()
    if ':' in text:
        try:
            parts = [float(x) for x in text.split(':')]
            if len(parts) in (2,3) and all(x >= 0 for x in parts):
                return sum(x * 60**i for i,x in enumerate(reversed(parts)))
        except ValueError: pass
        return float('nan')
    return number(value)

def browse(frame, category='', q='', sort='popular', limit=12, offset=0):
    rows = frame.copy()
    if category:
        rows = rows[rows['categories'].fillna('').astype(str).map(lambda s: category.casefold() in [x.strip().casefold() for x in s.split('|')])]
    if q.strip():
        query = q.strip().casefold()
        fields = [c for c in ('title','speaker_name','tags','about_talk') if c in rows]
        if fields:
            mask = rows[fields].fillna('').astype(str).apply(lambda col: col.str.casefold().str.contains(query, regex=False)).any(axis=1)
            rows = rows[mask]
    if sort in ('popular','least_viewed') and 'views' in rows:
        rows = rows.assign(_order=rows['views'].map(number)).sort_values('_order', ascending=sort=='least_viewed', na_position='last', kind='stable')
    elif sort in ('newest','oldest') and 'posted_date' in rows:
        def parse_date(x):
            return pd.to_datetime(str(x), errors='coerce', utc=True)
        rows = rows.assign(_order=rows['posted_date'].map(parse_date)).sort_values('_order', ascending=sort=='oldest', na_position='last', kind='stable')
    elif sort in ('shortest','longest') and 'duration' in rows:
        rows = rows.assign(_order=rows['duration'].map(duration)).sort_values('_order', ascending=sort=='shortest', na_position='last', kind='stable')
    elif sort == 'title' and 'title' in rows:
        rows = rows.assign(_order=rows['title'].fillna('').astype(str).str.casefold()).sort_values('_order', kind='stable')
    cols = [c for c in FIELDS if c in rows]
    return {'status':'success','total_talks':len(rows),'offset':offset,'limit':limit,'talks':json.loads(rows.iloc[offset:offset+limit][cols].to_json(orient='records'))}

class TedRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        target = urlsplit(newurl)
        if target.scheme != 'https' or target.hostname not in ('ted.com','www.ted.com') or target.username or target.password or target.port not in (None,443):
            raise ValueError('Unexpected redirect')
        return super().redirect_request(req,fp,code,msg,headers,newurl)

_cache = OrderedDict()
_lock = threading.Lock()
_slots = threading.BoundedSemaphore(4)

def valid_image(value):
    if not isinstance(value,str): return None
    try:
        u = urlsplit(value)
        if u.scheme == 'https' and u.hostname and not u.username and not u.password:
            return value
    except ValueError: pass
    return None

class PreviewMeta(HTMLParser):
    def __init__(self):
        super().__init__()
        self.images = {}
    def handle_starttag(self, tag, attrs):
        if tag != 'meta': return
        attrs = dict(attrs)
        key = attrs.get('property') or attrs.get('name')
        if key in ('og:image:secure_url','og:image','twitter:image'):
            image = valid_image(attrs.get('content'))
            if image: self.images.setdefault(key,image)

def lookup_thumbnail(slug):
    if not re.fullmatch(r'[a-zA-Z0-9_-]{1,250}', slug): raise ValueError('Invalid TED slug')
    with _lock:
        cached = _cache.get(slug)
        if cached and cached[0] > time.monotonic():
            _cache.move_to_end(slug)
            return cached[1]
    if not _slots.acquire(timeout=8): return None
    try:
        url = 'https://www.ted.com/services/v1/oembed.json?' + urlencode({'url': 'https://www.ted.com/talks/'+slug})
        request = Request(url, headers={'User-Agent':'TEDLearningPrototype/1.0', 'Accept':'application/json'})
        try:
            with build_opener(TedRedirect()).open(request, timeout=7) as result:
                payload = json.loads(result.read(262144))
            image = valid_image(payload.get('thumbnail_url'))
        except (OSError, ValueError, TypeError, AttributeError):
            image = None
        if not image:
            try:
                page = Request('https://www.ted.com/talks/'+slug, headers={'User-Agent':'TEDLearningPrototype/1.0','Accept':'text/html'})
                with build_opener(TedRedirect()).open(page, timeout=7) as response:
                    parser = PreviewMeta()
                    parser.feed(response.read(524288).decode('utf-8', errors='replace'))
                image = next((parser.images[k] for k in ('og:image:secure_url','og:image','twitter:image') if k in parser.images), None)
            except (OSError, ValueError, TypeError, AttributeError):
                image = None
        with _lock:
            _cache[slug] = (time.monotonic() + (86400 if image else 120), image)
            _cache.move_to_end(slug)
            while len(_cache) > 5000: _cache.popitem(last=False)
        return image
    finally:
        _slots.release()

def make_router(frame):
    router = APIRouter()
    @router.get('/talks/browse')
    def browse_talks(category: str = Query('',max_length=100), q: str = Query('',max_length=200), sort: str = Query('popular'), limit: int = Query(12,ge=1,le=60), offset: int = Query(0,ge=0)):
        if sort not in SORTS: raise HTTPException(400,'Unsupported sort option')
        return browse(frame,category,q,sort,limit,offset)
    @router.get('/talks/thumbnail/{slug}')
    def talk_thumbnail(slug: str):
        try: image = lookup_thumbnail(slug)
        except ValueError: raise HTTPException(400,'Invalid TED talk identifier')
        return {'thumbnail_url':image}
    return router
