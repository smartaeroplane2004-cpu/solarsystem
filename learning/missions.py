from django.http import Http404
from django.shortcuts import render

from .mission_data import GAME_NAMES, MISSIONS, PLANETS, PLANET_SOURCE


def mission(request, slug):
    if slug not in MISSIONS:
        raise Http404
    data = MISSIONS[slug]
    return render(request, 'learning/mission.html', {
        'mission': data,
        'slug': slug,
        'game_name': GAME_NAMES[data['game']],
        'mission_config': {**data, 'slug': slug, 'planets': PLANETS, 'gameName': GAME_NAMES[data['game']]},
        'planet_source': PLANET_SOURCE,
    })
