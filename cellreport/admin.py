from django.contrib import admin
from .models import Group, Member, Report, Attendance, Newcomer

@admin.register(Group)
class GroupAdmin(admin.ModelAdmin):
    list_display = ('name', 'leader_name', 'meeting_weekday', 'is_children_ministry')
    search_fields = ('name','leader_name')

@admin.register(Member)
class MemberAdmin(admin.ModelAdmin):
    list_display = ('name','group','phone','active')
    list_filter = ('group','active')
    search_fields = ('name','phone')

class AttendanceInline(admin.TabularInline):
    model = Attendance
    extra = 0

class NewcomerInline(admin.TabularInline):
    model = Newcomer
    extra = 0

@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ('group','report_date','total_attendances','created_by','created_at')
    list_filter = ('group','report_date')
    date_hierarchy = 'report_date'
    inlines = [AttendanceInline, NewcomerInline]
