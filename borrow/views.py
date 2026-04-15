from collections import Counter
from datetime import datetime

from django.db import OperationalError, ProgrammingError
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .models import BorrowRecord
from .notifications import send_borrow_email, send_due_notifications


def dashboard(request):
    today = timezone.now().date()
    records = []
    history_records = []
    database_ready = True
    analytics = {
        'total_borrowed': 0,
        'active_count': 0,
        'overdue_count': 0,
        'due_today_count': 0,
        'most_borrowed_item': 'No data yet',
    }

    try:
        send_due_notifications()
        records = BorrowRecord.objects.filter(is_returned=False).order_by('-date_borrowed')
        history_records = BorrowRecord.objects.filter(is_returned=True).order_by('-returned_at', '-date_borrowed')
        all_records = BorrowRecord.objects.all()
        item_counter = Counter(record.item for record in all_records)

        analytics = {
            'total_borrowed': all_records.count(),
            'active_count': records.count(),
            'overdue_count': records.filter(due_date__lt=today).count(),
            'due_today_count': records.filter(due_date=today).count(),
            'most_borrowed_item': item_counter.most_common(1)[0][0] if item_counter else 'No data yet',
        }
    except (OperationalError, ProgrammingError):
        database_ready = False

    return render(request, 'borrow/dashboard.html', {
        'records': records,
        'history_records': history_records,
        'today': today,
        'database_ready': database_ready,
        'analytics': analytics,
    })


def add_borrow(request):
    if request.method == 'POST':
        student_name = request.POST.get('student_name', '').strip()
        student_id = request.POST.get('student_id', '').strip()
        email = request.POST.get('email', '').strip()
        item = request.POST.get('item', '').strip()
        borrowed_on = request.POST.get('borrowed_on', '').strip()
        duration_days = request.POST.get('duration_days', '').strip()

        form_data = {
            'student_name': student_name,
            'student_id': student_id,
            'email': email,
            'item': item,
            'borrowed_on': borrowed_on,
            'duration_days': duration_days,
        }

        if not student_id.isdigit():
            return render(request, 'borrow/add_borrow.html', {
                'error': 'Student ID must contain numbers only.',
                'form_data': form_data,
            })

        if not duration_days.isdigit() or int(duration_days) <= 0:
            return render(request, 'borrow/add_borrow.html', {
                'error': 'Duration must be a number of days greater than zero.',
                'form_data': form_data,
            })

        try:
            borrowed_date = datetime.strptime(borrowed_on, '%Y-%m-%d').date()
        except ValueError:
            return render(request, 'borrow/add_borrow.html', {
                'error': 'Please enter a valid borrowed date.',
                'form_data': form_data,
            })

        try:
            record = BorrowRecord.objects.create(
                student_name=student_name,
                student_id=student_id,
                email=email,
                item=item,
                borrowed_on=borrowed_date,
                duration_days=int(duration_days),
            )
            send_borrow_email(record)
        except (OperationalError, ProgrammingError):
            return redirect('dashboard')

        return redirect('dashboard')

    return render(request, 'borrow/add_borrow.html', {
        'form_data': {
            'borrowed_on': timezone.localdate().isoformat(),
        },
    })


def student_detail(request, record_id):
    record = get_object_or_404(BorrowRecord, pk=record_id)

    if request.method == 'POST' and not record.is_returned:
        record.is_returned = True
        record.returned_at = timezone.now()
        record.save(update_fields=['is_returned', 'returned_at'])
        return redirect('history')

    return render(request, 'borrow/student_detail.html', {
        'record': record,
    })


def history(request):
    records = BorrowRecord.objects.filter(is_returned=True).order_by('-returned_at', '-date_borrowed')
    return render(request, 'borrow/history.html', {
        'records': records,
    })
