from django.urls import path
from . import views

urlpatterns = [
    path('pastor/reports/', views.pastor_reports, name='pastor_reports'),
    path('manager/', views.manager_dashboard, name='manager_dashboard'),
    path('manager/groups/', views.manager_groups, name='manager_groups'),
    path('manager/groups/<int:group_id>/members/', views.manage_members, name='manager_group_members'),
    path('manager/assign/', views.manager_assign, name='manager_assign'),
    path('export/xlsx/', views.export_reports_xlsx, name='export_reports_xlsx'),
    path('', views.dashboard, name='dashboard'),
    path('report/start/', views.report_start, name='report_start'),
    path('report/section/<int:step>/', views.report_wizard, name='report_wizard'),
    path('reports/', views.reports_list, name='reports_list'),
    path('members/manage/<int:group_id>/', views.manage_members, name='manage_members'),
]
