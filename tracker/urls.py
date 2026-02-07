from django.urls import path
from . import views

urlpatterns = [
    path('collect/', views.collect_data, name='collect_data'),
    path('dashboard/', views.dashboard_home, name='dashboard_home'),
    path('dashboard/submissions/', views.dashboard_submissions, name='dashboard_submissions'),
    path('dashboard/submissions/<int:pk>/', views.dashboard_detail, name='dashboard_detail'),
]