from django.urls import path

from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('add/', views.add_borrow, name='add_borrow'),
    path('student/<int:record_id>/', views.student_detail, name='student_detail'),
    path('history/', views.history, name='history'),
]
