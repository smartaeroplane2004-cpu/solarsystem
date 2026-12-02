from datetime import date, timedelta
from urllib.parse import urlencode

from django import forms
from django.contrib.auth.decorators import login_required
from django.db.models import Case, F, Value, When
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_http_methods, require_POST

from .models import TimetableTask


class TaskForm(forms.ModelForm):
    class Meta:
        model = TimetableTask
        fields = ['title', 'day', 'start_time', 'notes']
        labels = {'day': 'Date', 'start_time': 'Start time (optional)', 'notes': 'Notes (optional)'}
        widgets = {
            'day': forms.DateInput(format='%Y-%m-%d', attrs={'type': 'date'}),
            'start_time': forms.TimeInput(format='%H:%M', attrs={'type': 'time'}),
            'notes': forms.Textarea(attrs={'rows': 3}),
        }


def timetable_url(day):
    return f"{reverse('learning:timetable')}?{urlencode({'day': day.isoformat()})}"


@login_required
@require_http_methods(['GET', 'POST'])
def daily_timetable(request, task_id=None):
    tasks = TimetableTask.objects.filter(owner=request.user)
    selected_task = get_object_or_404(tasks, pk=task_id) if task_id is not None else None
    today = timezone.localdate()
    try:
        day = selected_task.day if selected_task else date.fromisoformat(request.GET.get('day', ''))
    except ValueError:
        day = today

    form = TaskForm(
        request.POST if request.method == 'POST' else None,
        initial={'day': day},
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
        return redirect(timetable_url(form.cleaned_data['day']))

    day_tasks = list(tasks.filter(day=day).order_by(F('start_time').asc(nulls_last=True), 'pk'))
    return render(request, 'learning/timetable.html', {
        'day': day,
        'today': today,
        'previous_day': day - timedelta(days=1) if day > date.min else None,
        'next_day': day + timedelta(days=1) if day < date.max else None,
        'tasks': day_tasks,
        'completed_count': sum(task.completed for task in day_tasks),
        'form': form,
        'selected_task': selected_task,
    })


@login_required
@require_POST
def change_task(request, task_id):
    tasks = TimetableTask.objects.filter(owner=request.user, pk=task_id)
    task = get_object_or_404(tasks)
    action = request.POST.get('action')
    if action == 'toggle':
        tasks.update(completed=Case(When(completed=True, then=Value(False)), default=Value(True)))
    elif action == 'delete':
        tasks.delete()
    else:
        raise Http404
    return redirect(timetable_url(task.day))
