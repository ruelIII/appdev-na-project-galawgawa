from datetime import timedelta

from django.db import models
from django.utils import timezone


class BorrowRecord(models.Model):
    student_name = models.CharField(max_length=255)
    student_id = models.CharField(max_length=100)
    email = models.EmailField()
    item = models.CharField(max_length=255)
    duration_days = models.PositiveIntegerField(default=1)
    borrowed_on = models.DateField(default=timezone.localdate)
    due_date = models.DateField(default=timezone.localdate)
    date_borrowed = models.DateTimeField(auto_now_add=True)
    is_returned = models.BooleanField(default=False)
    returned_at = models.DateTimeField(null=True, blank=True)
    borrow_email_sent = models.BooleanField(default=False)
    overdue_email_sent = models.BooleanField(default=False)
    reminder_email_sent = models.BooleanField(default=False)

    def save(self, *args, **kwargs):
        if self.borrowed_on and self.duration_days:
            self.due_date = self.borrowed_on + timedelta(days=self.duration_days)
        super().save(*args, **kwargs)

    @property
    def status(self):
        today = timezone.localdate()
        if self.is_returned:
            return 'Returned'
        if self.due_date < today:
            return 'Overdue'
        if self.due_date == today:
            return 'Due Today'
        return 'Active'

    def __str__(self):
        return f"{self.student_name} - {self.item}"
