import json

from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_POST

from .arcade_data import ARCADES
from .mission_data import MISSIONS
from .models import LeagueMember

LEAGUE_SIZE = 25
LEAGUE_NAMES = ('Quartz', 'Neon', 'Garnet', 'Titanium', 'Calcite', 'Argon', 'Pyrite', 'Carbon',
                'Fluorite', 'Cobalt', 'Feldspar', 'Copper', 'Topaz', 'Silicon')
TOPIC_KEYS = [f'{subject}:{slug}' for subject, topics in ARCADES.items() for slug in topics]
MISSION_KEYS = [f'mission:{slug}' for slug in MISSIONS]
LIMITS = {**{key: (3, 3) for key in TOPIC_KEYS}, **{key: (4, 0) for key in MISSION_KEYS}}


def progress_totals(member):
    return {
        'alias': f'Learner {(member.pk - 1) % LEAGUE_SIZE + 1}',
        'points': sum(steps + stars for steps, stars in member.progress.values()),
        'lessons': sum(member.progress.get(key, [0, 0])[0] == 3 for key in TOPIC_KEYS),
        'missions': sum(member.progress.get(key, [0, 0])[0] == 4 for key in MISSION_KEYS),
        'stars': sum(member.progress.get(key, [0, 0])[1] for key in TOPIC_KEYS),
        'member_id': member.pk,
    }


@login_required
@require_GET
@never_cache
def leaderboard(request):
    member = LeagueMember.objects.filter(user=request.user).first()
    context = {'member': member}
    if member and member.visible:
        league_number = (member.pk - 1) // LEAGUE_SIZE
        first = league_number * LEAGUE_SIZE + 1
        members = LeagueMember.objects.filter(pk__gte=first, pk__lt=first + LEAGUE_SIZE, visible=True)
        rows = sorted(map(progress_totals, members), key=lambda row: (-row['points'], row['member_id']))
        previous_points = None
        for position, row in enumerate(rows, start=1):
            if row['points'] != previous_points:
                rank = position
            row['rank'] = rank
            previous_points = row['points']
        name = LEAGUE_NAMES[league_number % len(LEAGUE_NAMES)]
        cycle = league_number // len(LEAGUE_NAMES) + 1
        context.update(
            league=name if cycle == 1 else f'{name} {cycle}',
            rows=rows, capacity=LEAGUE_SIZE,
            progress_keys={'topics': TOPIC_KEYS, 'missions': list(MISSIONS)},
            own=next(row for row in rows if row['member_id'] == member.pk),
        )
    return render(request, 'learning/leaderboard.html', context)


@login_required
@require_POST
def join(request):
    LeagueMember.objects.update_or_create(user=request.user, defaults={'visible': True})
    return redirect('learning:leaderboard')


@login_required
@require_POST
def leave(request):
    LeagueMember.objects.filter(user=request.user).update(visible=False)
    return redirect('learning:leaderboard')


@login_required
@require_POST
@never_cache
def sync_progress(request):
    if request.content_type != 'application/json' or len(request.body) > 8192:
        return JsonResponse({'error': 'Invalid progress update.'}, status=400)
    try:
        items = json.loads(request.body)
        if not isinstance(items, dict) or len(items) > len(LIMITS):
            raise ValueError
        for key, values in items.items():
            if key not in LIMITS or not isinstance(values, list) or len(values) != 2:
                raise ValueError
            if any(type(value) is not int or not 0 <= value <= limit for value, limit in zip(values, LIMITS[key])):
                raise ValueError
    except (ValueError, TypeError):
        return JsonResponse({'error': 'Invalid progress update.'}, status=400)

    with transaction.atomic():
        member = LeagueMember.objects.select_for_update().filter(user=request.user, visible=True).first()
        if member is None:
            return JsonResponse({'error': 'Join a league before sharing progress.'}, status=403)
        for key, (steps, stars) in items.items():
            old_steps, old_stars = member.progress.get(key, [0, 0])
            new_steps = max(steps, old_steps)
            member.progress[key] = [new_steps, max(stars, old_stars) if new_steps == LIMITS[key][0] else 0]
        member.save(update_fields=['progress'])
    return JsonResponse({'saved': True})
