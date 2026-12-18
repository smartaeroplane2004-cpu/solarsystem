from django.http import Http404
from django.shortcuts import render
import re

from .arcade_data import ARCADES, GAMES
from .teaching import STRETCH


def lesson_points(paragraph):
    # Split at sentence endings, keeping decimal numbers and quotations together.
    return re.split(r'(?:(?<=[.!?])|(?<=[.!?][”’]))\s+(?=[A-Z“])', paragraph)


def course(request, curriculum, topic_id=None):
    subject = curriculum['name'].lower()
    route = f'learning:{subject}'
    levels = []
    topics = []
    for level_id, level_name, lessons in curriculum['levels']:
        group = []
        for index, (title, paragraphs, exercise, answer) in enumerate(lessons, 1):
            identifier = f'{level_id}-{index}'
            activity = ARCADES[subject][identifier]
            game_name, instruction, game_art = GAMES[activity['game']]
            lesson = {
                'id': identifier, 'title': title, 'ideas': [lesson_points(paragraph) for paragraph in paragraphs],
                'exercise': exercise,
                'answer': answer, 'level': level_name, 'art': activity['art'], 'game_name': game_name,
                'game_art': game_art,
                'stretch': STRETCH[subject][identifier],
                'activity': {
                    **activity, 'gameName': game_name, 'instruction': instruction,
                    'key': f'{subject}:{identifier}',
                },
            }
            group.append(lesson)
        if subject == 'mathematics' and level_id == 'foundations':
            # Keep existing lesson anchors and tutor contexts stable.
            group = [group[0], *group[-2:], *group[1:-2]]
        topics.extend(group)
        levels.append((level_id, level_name, group))
    context = {'course': curriculum, 'subject': subject, 'subject_route': route,
               'topic_route': f'{route}_topic', 'levels': levels, 'topics': topics}
    if topic_id is None:
        return render(request, 'learning/course.html', context)
    for index, lesson in enumerate(topics):
        if lesson['id'] == topic_id:
            next_lesson = topics[index + 1] if index + 1 < len(topics) else None
            return render(request, 'learning/arcade_lesson.html', {
                **context, 'lesson': lesson, 'next_lesson': next_lesson,
            })
    raise Http404
