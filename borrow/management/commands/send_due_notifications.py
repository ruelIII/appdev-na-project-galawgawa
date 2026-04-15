from django.core.management.base import BaseCommand

from borrow.notifications import send_due_notifications


class Command(BaseCommand):
    help = 'Send overdue and due-tomorrow borrow notifications.'

    def handle(self, *args, **options):
        result = send_due_notifications()
        self.stdout.write(
            self.style.SUCCESS(
                f"Overdue emails sent: {result['overdue_sent']}, reminder emails sent: {result['reminder_sent']}"
            )
        )
