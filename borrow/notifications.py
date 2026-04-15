from datetime import timedelta

from django.conf import settings
from django.core.mail import send_mail
from django.utils import timezone

from .models import BorrowRecord


def send_borrow_email(record):
    if record.borrow_email_sent:
        return False

    sent_count = send_mail(
        subject='Borrow Confirmation',
        message=(
            f'Hello {record.student_name},\n\n'
            f'You borrowed "{record.item}" on {record.borrowed_on:%B %d, %Y}.\n'
            f'Please return it on or before {record.due_date:%B %d, %Y}.\n\n'
            'Thank you.'
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[record.email],
        fail_silently=False,
    )

    if sent_count:
        record.borrow_email_sent = True
        record.save(update_fields=['borrow_email_sent'])
        return True

    return False


def send_due_notifications():
    today = timezone.localdate()
    tomorrow = today + timedelta(days=1)
    active_records = BorrowRecord.objects.filter(is_returned=False)

    overdue_sent = 0
    reminder_sent = 0

    for record in active_records.filter(due_date__lt=today, overdue_email_sent=False):
        sent_count = send_mail(
            subject='Overdue Borrowed Item',
            message=(
                f'Hello {record.student_name},\n\n'
                f'Your borrowed item "{record.item}" is overdue.\n'
                f'It was due on {record.due_date:%B %d, %Y}.\n'
                'Please return it as soon as possible.'
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[record.email],
            fail_silently=False,
        )
        if sent_count:
            record.overdue_email_sent = True
            record.save(update_fields=['overdue_email_sent'])
            overdue_sent += 1

    for record in active_records.filter(due_date=tomorrow, reminder_email_sent=False):
        sent_count = send_mail(
            subject='Borrow Due Tomorrow',
            message=(
                f'Hello {record.student_name},\n\n'
                f'This is a reminder that "{record.item}" is due tomorrow, {record.due_date:%B %d, %Y}.'
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[record.email],
            fail_silently=False,
        )
        if sent_count:
            record.reminder_email_sent = True
            record.save(update_fields=['reminder_email_sent'])
            reminder_sent += 1

    return {
        'overdue_sent': overdue_sent,
        'reminder_sent': reminder_sent,
    }
