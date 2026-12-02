from django.conf import settings
from django.db import models


class TimetableTask(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    title = models.CharField(max_length=120)
    day = models.DateField()
    start_time = models.TimeField(null=True, blank=True)
    notes = models.CharField(max_length=500, blank=True)
    completed = models.BooleanField(default=False)

    class Meta:
        indexes = [models.Index(fields=['owner', 'day'])]
