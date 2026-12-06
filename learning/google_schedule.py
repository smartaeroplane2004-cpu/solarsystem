"""Read-only Google OAuth and schedule API client."""
import json
from datetime import date, datetime, time, timezone
from time import monotonic
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

AUTH_URL = 'https://accounts.google.com/o/oauth2/v2/auth'
TOKEN_URL = 'https://oauth2.googleapis.com/token'
REVOKE_URL = 'https://oauth2.googleapis.com/revoke'
CALENDAR_URL = 'https://www.googleapis.com/calendar/v3/calendars/primary/events'
COURSES_URL = 'https://classroom.googleapis.com/v1/courses'
SCOPES = (
    'https://www.googleapis.com/auth/calendar.events.readonly',
    'https://www.googleapis.com/auth/classroom.courses.readonly',
    'https://www.googleapis.com/auth/classroom.coursework.me.readonly',
)


class GoogleError(Exception):
    def __init__(self, status=None):
        self.status = status


def google_json(url, *, form=None, token=None, timeout=5):
    headers = {'Accept': 'application/json'}
    if token:
        headers['Authorization'] = f'Bearer {token}'
    request = Request(url, headers=headers, data=urlencode(form).encode() if form else None)
    try:
        with urlopen(request, timeout=timeout) as response:
            payload = response.read(2_000_000)
            result = json.loads(payload) if payload else {}
            if not isinstance(result, dict):
                raise GoogleError()
            return result
    except HTTPError as exc:
        status = exc.code
        exc.close()
        raise GoogleError(status) from None
    except (URLError, OSError, ValueError):
        raise GoogleError() from None


def token_request(config, **values):
    data = google_json(TOKEN_URL, form={'client_id': config.client_id, 'client_secret': config.client_secret, **values})
    try:
        access = data['access_token']
        expiry = int(data['expires_in'])
        if not isinstance(access, str) or not access or expiry <= 0:
            raise ValueError
    except (KeyError, TypeError, ValueError):
        raise GoogleError() from None
    return access, expiry, data.get('refresh_token')


def pages(url, field, token, deadline, **query):
    while True:
        remaining = deadline - monotonic()
        if remaining <= 0:
            raise GoogleError()
        page = google_json(f'{url}?{urlencode(query)}', token=token, timeout=min(5, remaining))
        yield from page.get(field, [])
        cursor = page.get('nextPageToken')
        if not cursor or cursor == query.get('pageToken'):
            break
        query['pageToken'] = cursor


def calendar_events(token, now, end):
    for item in pages(
        CALENDAR_URL, 'items', token, monotonic() + 8, singleEvents='true',
        timeMin=now.isoformat(), timeMax=end.isoformat(),
        fields='nextPageToken,items(summary,start)',
    ):
        start = item.get('start', {})
        if 'date' in start:
            when = date.fromisoformat(start['date'])
            all_day = True
        elif 'dateTime' in start:
            when = datetime.fromisoformat(start['dateTime'])
            all_day = False
        else:
            continue
        yield {'title': item.get('summary') or 'Calendar event', 'kind': 'Calendar event', 'when': when, 'all_day': all_day}


def classroom_deadlines(token, now, end):
    deadline = monotonic() + 8
    courses = pages(COURSES_URL, 'courses', token, deadline, studentId='me',
                    courseStates='ACTIVE', fields='nextPageToken,courses(id,name)')
    for course in courses:
        course_url = f"{COURSES_URL}/{quote(course['id'], safe='')}/courseWork"
        for item in pages(course_url, 'courseWork', token, deadline, courseWorkStates='PUBLISHED',
                          fields='nextPageToken,courseWork(title,dueDate,dueTime)'):
            due = item.get('dueDate')
            if not due:
                continue
            clock = item.get('dueTime')
            due_time = time(23, 59) if clock is None else time(clock.get('hours', 0), clock.get('minutes', 0), clock.get('seconds', 0))
            when = datetime.combine(date(due['year'], due['month'], due['day']), due_time, tzinfo=timezone.utc)
            if now <= when < end:
                yield {'title': item.get('title') or 'Classroom assignment', 'kind': 'Classroom deadline',
                       'course': course.get('name', ''), 'when': when}
