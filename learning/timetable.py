from datetime import date, timedelta
from urllib.parse import urlencode

from django import forms
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import F, Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_http_methods, require_POST

from .models import TaskCompletion, TimetableTask


class TaskForm(forms.ModelForm):
    repeat = forms.ChoiceField(choices=TimetableTask.Repeat.choices, required=False)

    class Meta:
        model = TimetableTask
        fields = ['title', 'day', 'start_time', 'repeat', 'repeat_until', 'notes']
        labels = {
            'day': 'Start date', 'start_time': 'Start time (optional)',
            'repeat_until': 'Repeat through (optional)', 'notes': 'Notes (optional)',
        }
        help_texts = {'repeat_until': 'Leave blank to keep repeating indefinitely.'}
        widgets = {
            'day': forms.DateInput(format='%Y-%m-%d', attrs={'type': 'date'}),
            'repeat_until': forms.DateInput(format='%Y-%m-%d', attrs={'type': 'date'}),
            'start_time': forms.TimeInput(format='%H:%M', attrs={'type': 'time'}),
            'notes': forms.Textarea(attrs={'rows': 3}),
        }

    def clean_repeat(self):
        return self.cleaned_data['repeat'] or TimetableTask.Repeat.ONCE

    def clean(self):
        cleaned = super().clean()
        start, end = cleaned.get('day'), cleaned.get('repeat_until')
        if cleaned.get('repeat') == TimetableTask.Repeat.ONCE:
            cleaned['repeat_until'] = None
        elif start and end and end < start:
            self.add_error('repeat_until', 'Choose a date on or after the start date.')
        elif cleaned.get('repeat') == TimetableTask.Repeat.WEEKDAYS and start and end:
            days_until_weekday = 7 - start.weekday() if start.weekday() >= 5 else 0
            if (end - start).days < days_until_weekday:
                self.add_error('repeat_until', 'Include at least one weekday in the repeat dates.')
        return cleaned


def timetable_url(day):
    return f"{reverse('learning:timetable')}?{urlencode({'day': day.isoformat()})}"


def tasks_on(tasks, day):
    candidates = tasks.filter(Q(day=day) | (Q(day__lt=day) & ~Q(repeat=TimetableTask.Repeat.ONCE))).filter(
        Q(repeat_until__isnull=True) | Q(repeat_until__gte=day)
    ).order_by(F('start_time').asc(nulls_last=True), 'pk')
    scheduled = [task for task in candidates if task.occurs_on(day)]
    completed = set(TaskCompletion.objects.filter(
        task_id__in=[task.pk for task in scheduled if task.day != day], day=day,
    ).values_list('task_id', flat=True))
    for task in scheduled:
        task.complete_for_day = task.completed if task.day == day else task.pk in completed
    return scheduled


@login_required
@require_http_methods(['GET', 'POST'])
def daily_timetable(request, task_id=None):
    tasks = TimetableTask.objects.filter(owner=request.user)
    selected_task = get_object_or_404(tasks, pk=task_id) if task_id is not None else None
    today = timezone.localdate()
    try:
        default_day = selected_task.day if selected_task else today
        day = date.fromisoformat(request.GET.get('day', default_day.isoformat()))
    except ValueError:
        day = today

    form = TaskForm(
        request.POST if request.method == 'POST' else None,
        initial={'day': selected_task.day if selected_task else day},
        instance=selected_task,
    )
    if request.method == 'POST' and form.is_valid():
        if selected_task:
            # Keep status changes made while the edit form was open.
            tasks.filter(pk=selected_task.pk).update(**form.cleaned_data)
        else:
            task = form.save(commit=False)
            task.owner = request.user
            task.save()
        destination = form.cleaned_data['day']
        if selected_task and selected_task.occurs_on(day):
            destination = day
        elif form.cleaned_data['repeat'] == TimetableTask.Repeat.WEEKDAYS and destination.weekday() >= 5:
            if (date.max - destination).days >= 7 - destination.weekday():
                destination += timedelta(days=7 - destination.weekday())
        return redirect(timetable_url(destination))

    day_tasks = tasks_on(tasks, day)
    return render(request, 'learning/timetable.html', {
        'day': day,
        'today': today,
        'previous_day': day - timedelta(days=1) if day > date.min else None,
        'next_day': day + timedelta(days=1) if day < date.max else None,
        'tasks': day_tasks,
        'completed_count': sum(task.complete_for_day for task in day_tasks),
        'form': form,
        'selected_task': selected_task,
    })


@login_required
@require_POST
@transaction.atomic
def change_task(request, task_id):
    task = get_object_or_404(TimetableTask.objects.select_for_update(), owner=request.user, pk=task_id)
    try:
        day = date.fromisoformat(request.POST.get('day', task.day.isoformat()))
    except ValueError:
        raise Http404 from None
    action = request.POST.get('action')
    if action in {'toggle', 'complete', 'reopen'}:
        if not task.occurs_on(day):
            raise Http404
        if day == task.day:
            task.completed = not task.completed if action == 'toggle' else action == 'complete'
            task.save(update_fields=['completed'])
        else:
            completions = TaskCompletion.objects.filter(task=task, day=day)
            if action == 'reopen' or (action == 'toggle' and completions.exists()):
                completions.delete()
            else:
                TaskCompletion.objects.get_or_create(task=task, day=day)
    elif action == 'delete':
        task.delete()
    else:
        raise Http404
    return redirect(timetable_url(day))
