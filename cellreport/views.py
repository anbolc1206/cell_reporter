from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib import messages
from django.urls import reverse
from .models import Group, Member, Report, Attendance, Newcomer
from .forms import (
    Section1Form, MemberFormSet, AttendanceFormSet, Section3Form,
    Section4CountForm, NewcomerFormSet, Section5Form, Section6Form
)
from datetime import date, timedelta

SESSION_KEY = 'report_wizard'

@login_required
def dashboard(request):
    # Worker sees own groups
    links = []
    if request.user.is_authenticated and not user_is_pastor(request.user):
        # find groups via mapping
        my_groups = Group.objects.filter(leader_links__user=request.user).distinct().order_by('name')
        links = list(my_groups.values('id','name'))
    return render(request, 'dashboard.html', {'my_groups': links})


@login_required
def report_start(request):
    # Reset session
    request.session[SESSION_KEY] = {}
    return redirect('report_wizard', step=1)

@login_required
def report_wizard(request, step: int):
    data = request.session.get(SESSION_KEY, {})
    if step == 1:
        initial = {}
        if request.method == 'POST':
            form = Section1Form(request.POST)
            if form.is_valid():
                cleaned = form.cleaned_data
                g = cleaned['group']
                # enforce group access for worker
                if not user_is_pastor(request.user):
                    allowed = Group.objects.filter(leader_links__user=request.user, id=g.id).exists()
                    if not allowed:
                        form.add_error('group', '沒有權限')
                        return render(request, 'wizard/section1.html', {'form': form})
                # if not children ministry, force leader name
                leader_name = cleaned.get('leader_name') or g.leader_name
                if not g.is_children_ministry and not leader_name:
                    form.add_error('leader_name', '此小組需帶入小組長姓名')
                else:
                    data['section1'] = {
                        'group_id': g.id,
                        'leader_name': leader_name or '',
                        'report_date': str(cleaned['report_date']),
                        'total_attendances': cleaned['total_attendances'],
                    }
                    request.session[SESSION_KEY] = data
                    return redirect('report_wizard', step=2)
        else:
            form = Section1Form()
        return render(request, 'wizard/section1.html', {'form': form})
    elif step == 2:
        # Members preview + attendance
        s1 = data.get('section1')
        if not s1:
            return redirect('report_wizard', step=1)
        group = get_object_or_404(Group, id=s1['group_id'])
        members = list(group.members.filter(active=True).order_by('name'))

        if request.method == 'POST':
            formset = AttendanceFormSet(request.POST, prefix='att')
            if formset.is_valid():
                att_rows = []
                for f in formset:
                    cd = f.cleaned_data
                    att_rows.append({
                        'member_id': cd['member_id'],
                        's': cd['S'] if cd['S'] not in (None, '') else None,
                        'c': cd['C'] if cd['C'] not in (None, '') else None,
                        'r': cd['R'] if cd['R'] not in (None, '') else None,
                    })
                data['section2'] = att_rows
                request.session[SESSION_KEY] = data
                return redirect('report_wizard', step=3)
        else:
            initial = []
            for m in members:
                initial.append({'member_id': m.id, 'member_name': m.name})
            formset = AttendanceFormSet(initial=initial, prefix='att')
        return render(request, 'wizard/section2.html', {
            'group': group,
            'members': members,
            'formset': formset,
        })
    elif step == 3:
        if request.method == 'POST':
            form = Section3Form(request.POST)
            if form.is_valid():
                data['section3'] = form.cleaned_data
                request.session[SESSION_KEY] = data
                return redirect('report_wizard', step=4)
        else:
            form = Section3Form()
        return render(request, 'wizard/section3.html', {'form': form})
    elif step == 4:
        if request.method == 'POST':
            count_form = Section4CountForm(request.POST, prefix='cnt')
            if count_form.is_valid():
                n = count_form.cleaned_data['newcomers_count']
                newcomer_formset = NewcomerFormSet(request.POST, prefix='nc', initial=[{}]*n)
                if n == 0:
                    data['section4'] = []
                    request.session[SESSION_KEY] = data
                    return redirect('report_wizard', step=5)
                if newcomer_formset.is_valid():
                    rows = []
                    for f in newcomer_formset:
                        cd = f.cleaned_data
                        if cd:
                            rows.append(cd)
                    if len(rows) != n:
                        messages.error(request, '請完整填寫所有新人資料')
                    else:
                        data['section4'] = rows
                        request.session[SESSION_KEY] = data
                        return redirect('report_wizard', step=5)
        else:
            count_form = Section4CountForm(prefix='cnt')
            newcomer_formset = None
            n = 0
        # Support dynamic count via query param
        try:
            n = int(request.GET.get('n','0'))
        except:
            n = 0
        if n and request.method != 'POST':
            newcomer_formset = NewcomerFormSet(prefix='nc', initial=[{}]*n)
        return render(request, 'wizard/section4.html', {
            'count_form': count_form,
            'newcomer_formset': newcomer_formset,
            'n': n,
        })
    elif step == 5:
        if request.method == 'POST':
            form = Section5Form(request.POST)
            if form.is_valid():
                data['section5'] = form.cleaned_data
                request.session[SESSION_KEY] = data
                return redirect('report_wizard', step=6)
        else:
            form = Section5Form()
        return render(request, 'wizard/section5.html', {'form': form})
    elif step == 6:
        if request.method == 'POST':
            form = Section6Form(request.POST)
            if form.is_valid():
                data['section6'] = form.cleaned_data
                # Persist all
                s1 = data.get('section1', {})
                group = get_object_or_404(Group, id=s1['group_id'])
                report = Report.objects.create(
                    group=group,
                    report_date=s1['report_date'],
                    total_attendances=s1['total_attendances'],
                    spiritual_state=data['section3']['spiritual_state'],
                    spiritual_note=data['section3']['spiritual_note'],
                    family_state=data['section3']['family_state'],
                    family_note=data['section3']['family_note'],
                    work_state=data['section3']['work_state'],
                    work_note=data['section3']['work_note'],
                    health_state=data['section3']['health_state'],
                    health_note=data['section3']['health_note'],
                    cell_summary=data.get('section5',{}).get('cell_summary',''),
                    coworker_meeting=form.cleaned_data['coworker_meeting'],
                    created_by=request.user,
                )
                # Attendance
                for row in data.get('section2', []):
                    mem = get_object_or_404(Member, id=row['member_id'])
                    Attendance.objects.create(
                        member=mem, report=report,
                        sunday = int(row['s']) if row['s'] else None,
                        cell = int(row['c']) if row['c'] else None,
                        rpg = int(row['r']) if row['r'] else None,
                    )
                # Newcomers
                for nc in data.get('section4', []):
                    Newcomer.objects.create(
                        report=report,
                        name=nc['name'],
                        phone=nc.get('phone',''),
                        is_christian=(nc['is_christian'] == '1'),
                        source=int(nc['source']),
                    )
                request.session.pop(SESSION_KEY, None)
                messages.success(request, '回報完成')
                return redirect('dashboard')
        else:
            form = Section6Form()
        return render(request, 'wizard/section6.html', {'form': form})
    else:
        return redirect('report_wizard', step=1)

@login_required
def manage_members(request, group_id):
    group = get_object_or_404(Group, id=group_id)
    members = list(group.members.order_by('name'))
    if request.method == 'POST':
        formset = MemberFormSet(request.POST, prefix='m')
        if formset.is_valid():
            # Upsert and delete as needed
            existing = {m.id: m for m in members}
            seen_ids = set()
            for f in formset:
                if f.cleaned_data.get('DELETE'):
                    mid = f.cleaned_data.get('member_id')
                    if mid and int(mid) in existing:
                        existing[int(mid)].delete()
                    continue
                name = f.cleaned_data.get('name')
                phone = f.cleaned_data.get('phone','')
                active = f.cleaned_data.get('active', True)
                mid = f.cleaned_data.get('member_id')
                if mid:
                    m = existing.get(int(mid))
                    if m:
                        m.name = name
                        m.phone = phone
                        m.active = active
                        m.save()
                        seen_ids.add(m.id)
                else:
                    m = Member.objects.create(group=group, name=name, phone=phone, active=active)
                    seen_ids.add(m.id)
            messages.success(request, '名單已更新')
            return redirect('manage_members', group_id=group.id)
    else:
        initial = [{'member_id': m.id, 'name': m.name, 'phone': m.phone, 'active': m.active} for m in members]
        formset = MemberFormSet(initial=initial, prefix='m')
    return render(request, 'members/manage.html', {'group': group, 'formset': formset})

@login_required
def reports_list(request):
    # Only '牧者' can see
    if not request.user.is_superuser and not request.user.groups.filter(name='pastor').exists():
        messages.error(request, '沒有權限')
        return redirect('dashboard')
    qs = Report.objects.select_related('group','created_by').order_by('-report_date','-id')[:200]
    return render(request, 'reports/list.html', {'reports': qs})

from django.contrib.auth.models import User, Group as AuthGroup
from django.http import HttpResponse
from openpyxl import Workbook
from io import BytesIO
from .models import GroupLeaderMapping
from django.db.models import Prefetch

def user_is_pastor(user):
    return user.is_superuser or user.groups.filter(name='pastor').exists()

@login_required
def manager_dashboard(request):
    # Only manager/pastor/superuser
    if not (request.user.is_superuser or request.user.groups.filter(name='pastor').exists() or request.user.groups.filter(name='manager').exists()):
        messages.error(request, '沒有權限')
        return redirect('dashboard')
    gcount = Group.objects.count()
    mcount = Member.objects.count()
    ucount = User.objects.count()
    return render(request, 'manager/dashboard.html', {'gcount': gcount, 'mcount': mcount, 'ucount': ucount})

@login_required
def manager_groups(request):
    if not (request.user.is_superuser or request.user.groups.filter(name='pastor').exists() or request.user.groups.filter(name='manager').exists()):
        messages.error(request, '沒有權限')
        return redirect('dashboard')
    if request.method == 'POST':
        # simple create/edit
        gid = request.POST.get('gid')
        name = request.POST.get('name','').strip()
        leader_name = request.POST.get('leader_name','').strip()
        weekday = int(request.POST.get('weekday','6'))
        is_child = request.POST.get('is_children_ministry') == 'on'
        if gid:
            g = Group.objects.get(id=int(gid))
            g.name = name or g.name
            g.leader_name = leader_name
            g.meeting_weekday = weekday
            g.is_children_ministry = is_child
            g.save()
            messages.success(request, '小組已更新')
        else:
            Group.objects.create(name=name, leader_name=leader_name, meeting_weekday=weekday, is_children_ministry=is_child)
            messages.success(request, '小組已新增')
        return redirect('manager_groups')
    groups = Group.objects.all().order_by('name')
    return render(request, 'manager/groups.html', {'groups': groups})

@login_required
def manager_assign(request):
    if not (request.user.is_superuser or request.user.groups.filter(name='pastor').exists() or request.user.groups.filter(name='manager').exists()):
        messages.error(request, '沒有權限')
        return redirect('dashboard')
    if request.method == 'POST':
        uid = int(request.POST.get('user_id'))
        gid = int(request.POST.get('group_id'))
        user = get_object_or_404(User, id=uid)
        group = get_object_or_404(Group, id=gid)
        GroupLeaderMapping.objects.get_or_create(user=user, group=group)
        messages.success(request, '已指派使用者到小組')
        return redirect('manager_assign')
    users = User.objects.all().order_by('username')
    groups = Group.objects.all().order_by('name')
    mappings = GroupLeaderMapping.objects.select_related('user','group').order_by('user__username','group__name')
    return render(request, 'manager/assign.html', {'users': users, 'groups': groups, 'mappings': mappings})

@login_required
def export_reports_xlsx(request):
    if not user_is_pastor(request.user):
        messages.error(request, '沒有權限')
        return redirect('dashboard')
    wb = Workbook()
    ws = wb.active
    ws.title = "報表"
    ws.append(['日期','小組','成員','主日','小組','RPG','小組長自述-靈命/家人/工作/健康','新人姓名','新人電話','是否基督徒','來源'])
    qs = Report.objects.select_related('group','created_by').prefetch_related(
        Prefetch('attendances', queryset=Attendance.objects.select_related('member')),
        Prefetch('newcomers', queryset=Newcomer.objects.all())
    ).order_by('-report_date','-id')[:1000]
    for r in qs:
        # pack notes
        note = f"S:{r.spiritual_state or ''}/{r.family_state or ''}/{r.work_state or ''}/{r.health_state or ''}"
        # one row per attendance; if none, still one row
        if r.attendances.all():
            for a in r.attendances.all():
                ws.append([
                    str(r.report_date), r.group.name, a.member.name,
                    a.sunday or '', a.cell or '', a.rpg or '',
                    note, '', '', '', ''
                ])
        else:
            ws.append([str(r.report_date), r.group.name, '', '', '', '', note, '', '', '', ''])
        for nc in r.newcomers.all():
            ws.append([str(r.report_date), r.group.name, '', '', '', '', '', nc.name, nc.phone, '是' if nc.is_christian else '否', '主日' if nc.source==1 else '小組'])
    bio = BytesIO()
    wb.save(bio)
    bio.seek(0)
    resp = HttpResponse(bio.read(), content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    resp['Content-Disposition'] = 'attachment; filename="reports.xlsx"'
    return resp

@login_required
def pastor_reports(request):
    if not user_is_pastor(request.user):
        messages.error(request, '沒有權限')
        return redirect('dashboard')
    # Simple mobile-friendly list of recent reports
    group_id = request.GET.get('group_id')
    qs = Report.objects.select_related('group','created_by').order_by('-report_date','-id')
    if group_id:
        try:
            gid = int(group_id)
            qs = qs.filter(group_id=gid)
        except ValueError:
            pass
    qs = qs[:300]
    groups = Group.objects.all().order_by('name')
    return render(request, 'pastor/reports_cards.html', {'reports': qs, 'groups': groups, 'selected_group_id': group_id})
