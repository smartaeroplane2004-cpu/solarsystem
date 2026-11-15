"""HTTP auth smoke test against a running app and its Neon database.

Creates a uniquely named test account and removes only that account/session.
Run: python scripts/verify_neon.py http://127.0.0.1:8001
"""
import http.cookiejar
import os
from pathlib import Path
import secrets
import sys
import urllib.parse
import urllib.request

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
import django
django.setup()

from django.contrib.auth import get_user_model
from django.contrib.sessions.models import Session
from django.db import connection

base = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8001'
assert connection.vendor == 'postgresql', 'This check requires Neon Postgres.'
assert connection.settings_dict['HOST'].endswith('.neon.tech'), 'Expected a Neon host.'
with connection.cursor() as cursor:
    cursor.execute('SELECT 1')
    assert cursor.fetchone() == (1,)
print('PASS: Neon Postgres connection and query')

cookies = http.cookiejar.CookieJar()
client = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cookies))
username = 'neon_smoke_' + secrets.token_hex(6)
password = secrets.token_urlsafe(24)
session_key = None

def cookie(name):
    return next((item.value for item in cookies if item.name == name), None)

def get(path):
    with client.open(base + path, timeout=30) as response:
        assert response.status == 200
        return response.read().decode()

def post(path, values):
    values = {**values, 'csrfmiddlewaretoken': cookie('csrftoken')}
    request = urllib.request.Request(
        base + path, data=urllib.parse.urlencode(values).encode(),
        headers={'Referer': base + path},
    )
    with client.open(request, timeout=30) as response:
        assert response.status == 200
        return response.read().decode(), urllib.parse.urlparse(response.url).path

try:
    get('/accounts/signup/')
    _, destination = post('/accounts/signup/', {
        'username': username, 'password1': password, 'password2': password,
    })
    assert destination == '/accounts/login/'
    user = get_user_model().objects.get(username=username)
    assert user.check_password(password)
    print('PASS: HTTP sign-up saved a hashed password in Neon')
    page, destination = post('/accounts/login/', {'username': username, 'password': password})
    assert destination == '/' and f'Welcome, {username}!' in page
    session_key = cookie('sessionid')
    session = Session.objects.get(session_key=session_key)
    assert session.get_decoded()['_auth_user_id'] == str(user.pk)
    print('PASS: HTTP login, home username, and session persisted in Neon')
    page, destination = post('/accounts/logout/', {})
    assert destination == '/' and f'Welcome, {username}!' not in page
    assert not Session.objects.filter(session_key=session_key).exists()
    print('PASS: HTTP logout removed the Neon session')
    get('/science/')
    with client.open(base + '/solar-system/', timeout=30) as response:
        assert response.status == 200
        assert urllib.parse.urlparse(response.url).path == '/static/solar-system.html'
    print('PASS: Science page and Solar System explorer')
finally:
    if session_key:
        Session.objects.filter(session_key=session_key).delete()
    get_user_model().objects.filter(username=username).delete()
    print('CLEANUP: temporary smoke-test account/session removed')
