from django.db import models
from django.contrib.auth.models import User

class Group(models.Model):
    name = models.CharField(max_length=100, unique=True)
    leader_name = models.CharField(max_length=50, blank=True, help_text='兒主可留空')
    meeting_weekday = models.IntegerField(default=4, help_text='0=周一,...,6=周日')
    meeting_time = models.TimeField(null=True, blank=True)
    is_children_ministry = models.BooleanField(default=False, help_text='兒主專用')

    def __str__(self):
        return self.name

class GroupLeaderMapping(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='group_links')
    group = models.ForeignKey('Group', on_delete=models.CASCADE, related_name='leader_links')

    class Meta:
        unique_together = ('user','group')

class Member(models.Model):

    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name='members')
    name = models.CharField(max_length=50)
    phone = models.CharField(max_length=20, blank=True)
    active = models.BooleanField(default=True)

    class Meta:
        unique_together = ('group', 'name')

    def __str__(self):
        return f"{self.name} ({self.group.name})"

class Report(models.Model):
    group = models.ForeignKey(Group, on_delete=models.PROTECT, related_name='reports')
    report_date = models.DateField()
    total_attendances = models.PositiveIntegerField(default=0)

    # Section 3: leader status
    class Trio(models.IntegerChoices):
        A = 1, '第一項'
        B = 2, '第二項'
        C = 3, '第三項'

    # 靈命光景：平穩得利、起伏不定、低沉疲乏
    spiritual_state = models.IntegerField(choices=[(1,'平穩得利'),(2,'起伏不定'),(3,'低沉疲乏')], null=True, blank=True)
    spiritual_note = models.TextField(blank=True)

    # 家人關係：一起禱告、相安無事、有所爭執
    family_state = models.IntegerField(choices=[(1,'一起禱告'),(2,'相安無事'),(3,'有所爭執')], null=True, blank=True)
    family_note = models.TextField(blank=True)

    # 工作人際：恩典夠用、忙而混亂、存在壓力
    work_state = models.IntegerField(choices=[(1,'恩典夠用'),(2,'忙而混亂'),(3,'存在壓力')], null=True, blank=True)
    work_note = models.TextField(blank=True)

    # 身體健康：有些運動、還算可以、生病疼痛
    health_state = models.IntegerField(choices=[(1,'有些運動'),(2,'還算可以'),(3,'生病疼痛')], null=True, blank=True)
    health_note = models.TextField(blank=True)

    # Section 5-6
    cell_summary = models.TextField(blank=True)  # 小組回報
    coworker_meeting = models.TextField(blank=True)  # 小組同工會

    created_by = models.ForeignKey(User, on_delete=models.PROTECT, related_name='created_reports')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.group.name} {self.report_date}"

class Attendance(models.Model):
    class Status(models.IntegerChoices):
        FULL = 1, '全程'
        LATE = 2, '遲到'
        EXCUSED = 3, '請假'
        ABSENT = 4, '未請假未出席'

    member = models.ForeignKey(Member, on_delete=models.CASCADE)
    report = models.ForeignKey(Report, on_delete=models.CASCADE, related_name='attendances')
    sunday = models.IntegerField(choices=Status.choices, null=True, blank=True)
    cell = models.IntegerField(choices=Status.choices, null=True, blank=True)
    rpg = models.IntegerField(choices=Status.choices, null=True, blank=True)

    class Meta:
        unique_together = ('member', 'report')

class Newcomer(models.Model):
    class Source(models.IntegerChoices):
        SUNDAY = 1, '主日'
        CELL = 2, '小組'

    report = models.ForeignKey(Report, on_delete=models.CASCADE, related_name='newcomers')
    name = models.CharField(max_length=50)
    phone = models.CharField(max_length=20, blank=True)
    is_christian = models.BooleanField(default=False)
    source = models.IntegerField(choices=Source.choices)

    def __str__(self):
        return self.name
