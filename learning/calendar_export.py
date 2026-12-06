"""Read-only iCalendar exports and account-specific subscription links."""
from datetime import timedelta
from secrets import compare_digest

from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.http import Http404, HttpResponse
from django.shortcuts import render
from django.urls import reverse
from django.utils import timezone
from django.utils.crypto import salted_hmac
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_safe

from .models import Notice, TimetableTask


def calendar_key(user):
    # Ties access to the account's current credentials without storing a second secret.
    return salted_hmac('study-hub.calendar.v1', f'{user.pk}:{user.password}', algorithm='sha256').hexdigest()


def ical_text(value):
    return (value.replace('\\', '\\\\').replace('\r\n', '\n').replace('\r', '\n')
            .replace('\n', '\\n').replace(';', '\\;').replace(',', '\\,'))


def fold_line(line):
    parts = []
    part = bytearray()
    for character in line:
        encoded = character.encode('utf-8')
        if len(part) + len(encoded) > 75:
            parts.append(bytes(part))
            part = bytearray(b' ')
        part.extend(encoded)
    parts.append(bytes(part))
    return b'\r\n'.join(parts)


def occurrence_value(day, start_time):
    value = f'{day.year:04d}{day.month:02d}{day.day:02d}'
    return f'{value}T{start_time:%H%M%S}' if start_time else value


def event_lines(item, kind, stamp, domain):
    day = item.day
    rules = {
        TimetableTask.Repeat.DAILY: 'FREQ=DAILY',
        TimetableTask.Repeat.WEEKDAYS: 'FREQ=WEEKLY;BYDAY=MO,TU,WE,TH,FR',
        TimetableTask.Repeat.WEEKLY: 'FREQ=WEEKLY',
    }
    rule = rules.get(item.repeat) if kind == 'task' else None
    if kind == 'task' and item.repeat == TimetableTask.Repeat.WEEKDAYS and day.weekday() >= 5:
        offset = 7 - day.weekday()
        if (day.max - day).days < offset:
            return
        day += timedelta(days=offset)
    if kind == 'task' and item.repeat_until and day > item.repeat_until:
        return
    start = occurrence_value(day, item.start_time)
    date_parameter = '' if item.start_time else ';VALUE=DATE'
    yield 'BEGIN:VEVENT'
    yield f'UID:{kind}-{item.pk}@{domain}'
    yield f'DTSTAMP:{stamp}'
    yield f'DTSTART{date_parameter}:{start}'
    yield f'SUMMARY:{ical_text(item.title)}'
    yield 'CLASS:PRIVATE'
    yield 'TRANSP:TRANSPARENT'
    yield f'CATEGORIES:{item.get_category_display() if kind == "notice" else "Timetable"}'
    if item.notes:
        yield f'DESCRIPTION:{ical_text(item.notes)}'
    if kind == 'notice' and item.location:
        yield f'LOCATION:{ical_text(item.location)}'
    if rule:
        if item.repeat_until:
            rule += ';UNTIL=' + occurrence_value(item.repeat_until, item.start_time)
        yield 'RRULE:' + rule
    yield 'END:VEVENT'


def calendar_response(request, user, download=False):
    stamp = timezone.now().strftime('%Y%m%dT%H%M%SZ')
    domain = request.get_host().split(':', 1)[0]
    lines = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Study Hub//Planner Calendar//EN',
             'CALSCALE:GREGORIAN', 'X-WR-CALNAME:Study Hub Planner']
    for kind, model in [('task', TimetableTask), ('notice', Notice)]:
        for item in model.objects.filter(owner=user).order_by('day', 'pk').iterator():
            lines.extend(event_lines(item, kind, stamp, domain))
    lines.append('END:VCALENDAR')
    response = HttpResponse(b'\r\n'.join(map(fold_line, lines)) + b'\r\n', content_type='text/calendar; charset=utf-8')
    if download:
        response['Content-Disposition'] = 'attachment; filename="study-hub.ics"'
    response['X-Robots-Tag'] = 'noindex, nofollow'
    return response


@login_required
@require_safe
@never_cache
def connect_calendar(request):
    subscription = reverse('learning:calendar_feed', args=[request.user.pk, calendar_key(request.user)])
    result = render(request, 'learning/calendar.html', {'subscription': request.build_absolute_uri(subscription)})
    result['Referrer-Policy'] = 'no-referrer'
    return result


@login_required
@require_safe
@never_cache
def download_calendar(request):
    return calendar_response(request, request.user, download=True)


@require_safe
@never_cache
def calendar_feed(request, user_id, key):
    if len(key) != 64 or not key.isascii():
        raise Http404
    user = get_user_model().objects.filter(pk=user_id, is_active=True).first()
    if user is None or not compare_digest(key, calendar_key(user)):
        raise Http404
    return calendar_response(request, user)
