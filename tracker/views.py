from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from django.db.models import Count
from django.db.models.functions import TruncDate, ExtractWeekDay
from datetime import timedelta
import json

from .models import Project, Submission


@csrf_exempt
def collect_data(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'POST only'}, status=400)
    try:
        data = json.loads(request.body)
        api_key = data.get('api_key')
        payload = data.get('data')
        project = Project.objects.get(api_key=api_key)
        Submission.objects.create(project=project, payload=payload)
        return JsonResponse({'status': 'success'})
    except Project.DoesNotExist:
        return JsonResponse({'error': 'Invalid API key'}, status=401)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


# ─── Helpers ───

def _base_ctx(request):
    projects = Project.objects.all()
    project_id = request.GET.get('project')
    selected = None
    if projects.exists():
        if project_id:
            selected = projects.filter(id=project_id).first()
        if not selected:
            selected = projects.first()

    total_all_time = orders_count = contacts_count = 0
    total_revenue = 0.0
    if selected:
        for s in selected.submission_set.all():
            p = s.payload if isinstance(s.payload, dict) else {}
            ft = p.get('form_type', '')
            total_all_time += 1
            if ft == 'bakery_order':
                orders_count += 1
                total_revenue += float(p.get('order_total', 0))
            elif ft == 'contact_message':
                contacts_count += 1

    return {
        'projects': projects,
        'selected_project': selected,
        'total_all_time': total_all_time,
        'orders_count': orders_count,
        'contacts_count': contacts_count,
        'total_revenue': total_revenue,
    }


def _proc(s):
    payload = s.payload if isinstance(s.payload, dict) else {}
    local_time = timezone.localtime(s.created_at)
    return {
        'id': s.id, 'payload': payload,
        'form_type': payload.get('form_type', 'unknown'),
        'created_at': local_time,
        'day_name': local_time.strftime('%A'),
        'date_str': local_time.strftime('%b %d, %Y'),
        'time_str': local_time.strftime('%I:%M %p'),
        'payload_json': json.dumps(payload, indent=2),
    }


def _filter(request, qs):
    now = timezone.now()
    df = request.GET.get('date_filter', 'all')
    d_from = request.GET.get('date_from', '')
    d_to = request.GET.get('date_to', '')

    if df == 'today': qs = qs.filter(created_at__date=now.date())
    elif df == 'yesterday': qs = qs.filter(created_at__date=now.date() - timedelta(days=1))
    elif df == 'week': qs = qs.filter(created_at__date__gte=now.date() - timedelta(days=now.weekday()))
    elif df == 'month': qs = qs.filter(created_at__year=now.year, created_at__month=now.month)
    elif df == 'custom' and d_from:
        qs = qs.filter(created_at__date__gte=d_from)
        if d_to: qs = qs.filter(created_at__date__lte=d_to)

    ftf = request.GET.get('form_type', 'all')
    sq = request.GET.get('search', '').strip()

    out = []
    for s in qs:
        item = _proc(s)
        if ftf != 'all' and item['form_type'] != ftf: continue
        if sq and sq.lower() not in json.dumps(item['payload']).lower(): continue
        out.append(item)

    return out, {'date_filter': df, 'date_from': d_from, 'date_to': d_to, 'form_type_filter': ftf, 'search_query': sq}


# ─── Views ───

def dashboard_home(request):
    ctx = _base_ctx(request)
    sel = ctx['selected_project']
    if not sel:
        ctx.update({'today_count': 0, 'daily_labels_json': '[]', 'daily_data_json': '[]',
                     'dow_data_json': json.dumps([0]*7), 'day_names_json': json.dumps(['Sun','Mon','Tue','Wed','Thu','Fri','Sat']),
                     'recent_submissions': []})
        return render(request, 'tracker/dashboard_home.html', ctx)

    now = timezone.now()
    qs = sel.submission_set.all().order_by('-created_at')
    ctx['today_count'] = qs.filter(created_at__date=now.date()).count()

    all_proc, _ = _filter(request, qs)
    ctx['recent_submissions'] = all_proc[:10]

    seven_ago = now.date() - timedelta(days=6)
    daily_qs = sel.submission_set.filter(created_at__date__gte=seven_ago).annotate(date=TruncDate('created_at')).values('date').annotate(count=Count('id')).order_by('date')
    dm = {i['date']: i['count'] for i in daily_qs}
    dl, dd = [], []
    for i in range(7):
        d = seven_ago + timedelta(days=i)
        dl.append(d.strftime('%a %d')); dd.append(dm.get(d, 0))

    dow_qs = sel.submission_set.annotate(weekday=ExtractWeekDay('created_at')).values('weekday').annotate(count=Count('id')).order_by('weekday')
    dw = [0]*7
    for i in dow_qs: dw[i['weekday']-1] = i['count']

    ctx.update({'daily_labels_json': json.dumps(dl), 'daily_data_json': json.dumps(dd),
                'dow_data_json': json.dumps(dw), 'day_names_json': json.dumps(['Sun','Mon','Tue','Wed','Thu','Fri','Sat'])})
    return render(request, 'tracker/dashboard_home.html', ctx)


def dashboard_submissions(request):
    ctx = _base_ctx(request)
    sel = ctx['selected_project']
    if not sel:
        ctx.update({'submissions': [], 'total_count': 0, 'form_types': [], 'date_filter': 'all',
                     'date_from': '', 'date_to': '', 'form_type_filter': 'all', 'search_query': ''})
        return render(request, 'tracker/submissions.html', ctx)

    qs = sel.submission_set.all().order_by('-created_at')
    proc, fctx = _filter(request, qs)
    ctx.update(fctx)
    ctx['submissions'] = proc
    ctx['total_count'] = len(proc)
    return render(request, 'tracker/submissions.html', ctx)


def dashboard_detail(request, pk):
    ctx = _base_ctx(request)
    sel = ctx['selected_project']
    submission = get_object_or_404(Submission, pk=pk, project=sel) if sel else get_object_or_404(Submission, pk=pk)
    payload = submission.payload if isinstance(submission.payload, dict) else {}
    local_time = timezone.localtime(submission.created_at)
    ctx.update({
        'submission': submission, 'payload': payload,
        'form_type': payload.get('form_type', 'unknown'),
        'day_name': local_time.strftime('%A'),
        'date_str': local_time.strftime('%b %d, %Y'),
        'time_str': local_time.strftime('%I:%M %p'),
        'payload_json': json.dumps(payload),
    })
    return render(request, 'tracker/submission_detail.html', ctx)