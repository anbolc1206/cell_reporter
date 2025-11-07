from django import forms
from django.forms import formset_factory, BaseFormSet
from .models import Group, Member, Report, Attendance, Newcomer
from datetime import date, timedelta
import datetime as pydt

class Section1Form(forms.Form):
    group = forms.ModelChoiceField(label='小組', queryset=Group.objects.all())
    leader_name = forms.CharField(label='小組長', required=False, widget=forms.TextInput(attrs={'readonly':'readonly'}))
    report_date = forms.DateField(label='聚會日期', widget=forms.DateInput(attrs={'type':'date'}))
    total_attendances = forms.IntegerField(label='本次小組聚會人數', min_value=0)

    def clean(self):
        cleaned = super().clean()
        group = cleaned.get('group')
        d = cleaned.get('report_date')
        if group and d:
            # Only allow the latest or previous meeting date based on group's meeting_weekday
            weekday = group.meeting_weekday  # 0-6
            today = date.today()
            # find most recent 'weekday' on or before today
            delta = (today.weekday() - weekday) % 7
            latest = today - timedelta(days=delta)
            prev = latest - timedelta(days=7)
            if not (d == latest or d == prev):
                raise forms.ValidationError(f'日期僅可選擇最近兩次聚會日：{latest} 或 {prev}')
        return cleaned

class MemberInlineForm(forms.Form):
    member_id = forms.IntegerField(widget=forms.HiddenInput(), required=False)
    name = forms.CharField(label='姓名', max_length=50)
    phone = forms.CharField(label='電話', max_length=20, required=False)
    active = forms.BooleanField(label='啟用', required=False, initial=True)

MemberFormSet = formset_factory(MemberInlineForm, extra=0, can_delete=True)

class AttendanceForm(forms.Form):
    member_id = forms.IntegerField(widget=forms.HiddenInput())
    member_name = forms.CharField(disabled=True, required=False)
    S = forms.ChoiceField(label='主日崇拜', widget=forms.RadioSelect, choices=[(1,'全程'),(2,'遲到'),(3,'請假'),(4,'未請假未出席')])
    C = forms.ChoiceField(label='小組出席', widget=forms.RadioSelect, choices=[(1,'全程'),(2,'遲到'),(3,'請假'),(4,'未請假未出席')])
    R = forms.ChoiceField(label='RPG', widget=forms.RadioSelect, choices=[(1,'全程'),(2,'遲到'),(3,'請假'),(4,'未請假未出席')])

AttendanceFormSet = formset_factory(AttendanceForm, extra=0)

class Section3Form(forms.Form):
    spiritual_state = forms.ChoiceField(choices=[(1,'平穩得利'),(2,'起伏不定'),(3,'低沉疲乏')])
    spiritual_note = forms.CharField(required=False, widget=forms.Textarea(attrs={'rows':3}))
    family_state = forms.ChoiceField(choices=[(1,'一起禱告'),(2,'相安無事'),(3,'有所爭執')])
    family_note = forms.CharField(required=False, widget=forms.Textarea(attrs={'rows':3}))
    work_state = forms.ChoiceField(choices=[(1,'恩典夠用'),(2,'忙而混亂'),(3,'存在壓力')])
    work_note = forms.CharField(required=False, widget=forms.Textarea(attrs={'rows':3}))
    health_state = forms.ChoiceField(choices=[(1,'有些運動'),(2,'還算可以'),(3,'生病疼痛')])
    health_note = forms.CharField(required=False, widget=forms.Textarea(attrs={'rows':3}))

class Section4CountForm(forms.Form):
    newcomers_count = forms.IntegerField(label='本週新人數', min_value=0, initial=0)

class NewcomerForm(forms.Form):
    name = forms.CharField(label='姓名', max_length=50)
    phone = forms.CharField(label='電話', max_length=20, required=False)
    is_christian = forms.ChoiceField(label='是否為基督徒', choices=[('0','否'),('1','是')])
    source = forms.ChoiceField(label='來源', choices=[('1','主日'),('2','小組')])

NewcomerFormSet = formset_factory(NewcomerForm, extra=0)

class Section5Form(forms.Form):
    cell_summary = forms.CharField(label='小組回報', widget=forms.Textarea(attrs={'rows':5}))

class Section6Form(forms.Form):
    coworker_meeting = forms.CharField(label='小組同工會（決議或建議）', widget=forms.Textarea(attrs={'rows':5}))

class ManagerAssignForm(forms.Form):
    user_id = forms.IntegerField(label='使用者ID')
    group_id = forms.IntegerField(label='小組ID')
