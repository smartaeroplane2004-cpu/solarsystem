import base64
import hashlib
import json
import os
from dataclasses import dataclass
from datetime import timedelta
from secrets import compare_digest, token_urlsafe
from time import time
from urllib.parse import urlencode, urlsplit

from cryptography.fernet import Fernet, InvalidToken
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_POST

from .google_schedule import (
    AUTH_URL, REVOKE_URL, SCOPES, GoogleError, calendar_events,
    classroom_deadlines, google_json, token_request,
)

PENDING = 'google_schedule_pending'
CONNECTION = 'google_schedule_connection'


@dataclass
class GoogleConfig:
    client_id: str
    client_secret: str
    redirect_uri: str
    cipher: Fernet


def configuration():
    values = [os.getenv(name, '') for name in (
        'GOOGLE_SCHEDULE_CLIENT_ID', 'GOOGLE_SCHEDULE_CLIENT_SECRET',
        'GOOGLE_SCHEDULE_REDIRECT_URI', 'GOOGLE_SCHEDULE_TOKEN_KEY',
    )]
    if not all(values):
        return None
    try:
        uri = urlsplit(values[2])
        local_http = uri.scheme == 'http' and uri.hostname in {'127.0.0.1', 'localhost', '::1'}
        if not uri.hostname or uri.query or uri.fragment or not (uri.scheme == 'https' or local_http):
            return None
        return GoogleConfig(*values[:3], Fernet(values[3]))
    except ValueError:
        return None


def read_connection(request, config):
    encrypted = request.session.get(CONNECTION)
    if encrypted:
        try:
            result = json.loads(config.cipher.decrypt(encrypted.encode()))
            if result['owner'] == str(request.user.pk):
                return result
        except (InvalidToken, ValueError, KeyError):
            pass
        request.session.pop(CONNECTION, None)
    return None


def save_connection(request, config, access, expires_in, refresh):
    value = {'owner': str(request.user.pk), 'access': access, 'refresh': refresh, 'expires': time() + expires_in}
    request.session[CONNECTION] = config.cipher.encrypt(json.dumps(value).encode()).decode()
    return value


def sample_schedule(now):
    return [
        {'title': 'Astronomy club', 'kind': 'Calendar event', 'when': now + timedelta(days=1)},
        {'title': 'Moon phases worksheet', 'kind': 'Classroom deadline', 'course': 'Sample Science', 'when': now + timedelta(days=3)},
    ]


@login_required
@require_GET
@never_cache
def schedule(request):
    config = configuration()
    connection = read_connection(request, config) if config else None
    now = timezone.now()
    end = now + timedelta(days=30)
    warnings = []
    items = []
    if connection and connection['expires'] <= time() + 60:
        try:
            if not connection['refresh']:
                raise GoogleError(400)
            access, expires, refresh = token_request(config, grant_type='refresh_token', refresh_token=connection['refresh'])
            connection = save_connection(request, config, access, expires, refresh or connection['refresh'])
        except GoogleError as exc:
            if exc.status in {400, 401}:
                request.session.pop(CONNECTION, None)
                connection = None
                warnings.append('Google access expired. Connect again to see your schedule.')
            else:
                warnings.append('Could not refresh your Google connection. Try reloading this page.')

    if connection and not warnings:
        for label, fetch in [('Google Calendar', calendar_events), ('Google Classroom', classroom_deadlines)]:
            try:
                items.extend(fetch(connection['access'], now, end))
            except GoogleError as exc:
                if exc.status == 401:
                    request.session.pop(CONNECTION, None)
                    connection = None
                    items = []
                    warnings = ['Google access expired. Connect again to see your schedule.']
                    break
                warnings.append(f'{label} could not load all items. Check its permissions or try again.')
    elif not connection:
        items = sample_schedule(now)

    return render(request, 'learning/schedule.html', {
        'items': items, 'connected': bool(connection), 'configured': bool(config),
        'sample': not connection and not warnings, 'warnings': warnings,
    })


@login_required
@require_POST
@never_cache
def connect(request):
    config = configuration()
    if not config:
        return redirect('learning:schedule')
    state, verifier = token_urlsafe(32), token_urlsafe(48)
    request.session[PENDING] = {'state': state, 'verifier': verifier, 'owner': str(request.user.pk), 'expires': time() + 600}
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip('=')
    return redirect(f'{AUTH_URL}?{urlencode({
        "client_id": config.client_id, "redirect_uri": config.redirect_uri, "response_type": "code",
        "scope": " ".join(SCOPES), "state": state, "access_type": "offline", "prompt": "consent select_account",
        "code_challenge": challenge, "code_challenge_method": "S256",
    })}')


@login_required
@require_GET
@never_cache
def callback(request):
    config = configuration()
    pending = request.session.pop(PENDING, None)
    state = request.GET.get('state', '')
    code = request.GET.get('code')
    if not (config and pending and state.isascii() and compare_digest(state, pending['state'])
            and pending['owner'] == str(request.user.pk) and pending['expires'] > time()):
        messages.error(request, 'This Google connection attempt expired. Please start again.')
    elif not code or request.GET.get('error'):
        messages.info(request, 'Google access was not granted.')
    else:
        try:
            access, expiry, refresh = token_request(config, grant_type='authorization_code', code=code,
                                                    redirect_uri=config.redirect_uri, code_verifier=pending['verifier'])
            save_connection(request, config, access, expiry, refresh)
            messages.success(request, 'Google account connected.')
        except GoogleError:
            messages.error(request, 'Could not connect to Google. Please try again.')
    return redirect('learning:schedule')


@login_required
@require_POST
@never_cache
def disconnect(request):
    config = configuration()
    connection = read_connection(request, config) if config else None
    request.session.pop(CONNECTION, None)
    request.session.pop(PENDING, None)
    if connection:
        try:
            google_json(REVOKE_URL, form={'token': connection['refresh'] or connection['access']})
        except GoogleError:
            messages.info(request, 'Disconnected here. You can also remove access in your Google Account.')
    return redirect('learning:schedule')
