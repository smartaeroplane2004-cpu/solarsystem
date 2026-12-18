from django.conf import settings
from django.db import models


class TimetableTask(models.Model):
    class Repeat(models.TextChoices):
        ONCE = 'once', 'Does not repeat'
        DAILY = 'daily', 'Every day'
        WEEKDAYS = 'weekdays', 'Weekdays (Monday to Friday)'
        WEEKLY = 'weekly', 'Every week'

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    title = models.CharField(max_length=120)
    day = models.DateField()
    start_time = models.TimeField(null=True, blank=True)
    notes = models.CharField(max_length=500, blank=True)
    completed = models.BooleanField(default=False)
    repeat = models.CharField(max_length=8, choices=Repeat.choices, default=Repeat.ONCE, db_default=Repeat.ONCE)
    repeat_until = models.DateField(null=True, blank=True)

    def occurs_on(self, day):
        if day < self.day or (self.repeat_until and day > self.repeat_until):
            return False
        if self.repeat == self.Repeat.WEEKDAYS:
            return day.weekday() < 5
        if self.repeat == self.Repeat.WEEKLY:
            return day.weekday() == self.day.weekday()
        return self.repeat == self.Repeat.DAILY or day == self.day

    class Meta:
        indexes = [models.Index(fields=['owner', 'day'])]


class TaskCompletion(models.Model):
    task = models.ForeignKey(TimetableTask, on_delete=models.CASCADE)
    day = models.DateField()

    class Meta:
        constraints = [models.UniqueConstraint(fields=['task', 'day'], name='unique_task_completion_day')]


class Notice(models.Model):
    class Category(models.TextChoices):
        COMPETITION = 'competition', 'Competition'
        TEST = 'test', 'Test'
        APPOINTMENT = 'appointment', 'Appointment'
        DEADLINE = 'deadline', 'Deadline'
        OTHER = 'other', 'Other'

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    title = models.CharField(max_length=120)
    category = models.CharField(max_length=12, choices=Category.choices, default=Category.OTHER)
    day = models.DateField()
    start_time = models.TimeField(null=True, blank=True)
    location = models.CharField(max_length=120, blank=True)
    notes = models.CharField(max_length=500, blank=True)
    completed = models.BooleanField(default=False)

    class Meta:
        indexes = [models.Index(fields=['owner', 'day'])]


class LeagueMember(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    visible = models.BooleanField(default=True)
    progress = models.JSONField(default=dict, blank=True)
