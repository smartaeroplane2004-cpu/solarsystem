from django import forms
from django.contrib.auth.decorators import login_required
from django.db.models import F, Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_http_methods, require_POST

from .models import Notice


class NoticeForm(forms.ModelForm):
    class Meta:
        model = Notice
        fields = ['title', 'category', 'day', 'start_time', 'location', 'notes']
        labels = {'day': 'Date', 'start_time': 'Time (optional)', 'location': 'Location (optional)', 'notes': 'Notes (optional)'}
        widgets = {
            'day': forms.DateInput(format='%Y-%m-%d', attrs={'type': 'date'}),
            'start_time': forms.TimeInput(format='%H:%M', attrs={'type': 'time'}),
            'notes': forms.Textarea(attrs={'rows': 3}),
        }


@login_required
@require_http_methods(['GET', 'POST'])
def board(request, notice_id=None):
    notices = Notice.objects.filter(owner=request.user)
    selected = get_object_or_404(notices, pk=notice_id) if notice_id is not None else None
    today = timezone.localdate()
    form = NoticeForm(
        request.POST if request.method == 'POST' else None,
        instance=selected,
        initial=None if selected else {'day': today},
    )
    if request.method == 'POST' and form.is_valid():
        if selected:
            notices.filter(pk=selected.pk).update(**form.cleaned_data)
        else:
            notice = form.save(commit=False)
            notice.owner = request.user
            notice.save()
        return redirect('learning:notices')

    category = request.GET.get('category', '')
    if category in Notice.Category.values:
        notices = notices.filter(category=category)
    return render(request, 'learning/notices.html', {
        'form': form, 'selected': selected, 'category': category, 'categories': Notice.Category.choices,
        'upcoming': notices.filter(day__gte=today, completed=False).order_by('day', F('start_time').asc(nulls_last=True), 'pk'),
        'history': notices.filter(Q(day__lt=today) | Q(completed=True)).order_by('-day', F('start_time').asc(nulls_last=True), 'pk'),
    })


@login_required
@require_POST
def change_notice(request, notice_id):
    notice = get_object_or_404(Notice, owner=request.user, pk=notice_id)
    action = request.POST.get('action')
    if action == 'delete':
        notice.delete()
    elif action in {'complete', 'reopen'}:
        Notice.objects.filter(owner=request.user, pk=notice.pk).update(completed=action == 'complete')
    else:
        raise Http404
    return redirect('learning:notices')
