import calendar
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db.models import F
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.dateparse import parse_date
from django.views.decorators.http import require_POST
from .models import TYPES, Document

SIGNATURES = {'.pdf': b'%PDF', '.jpg': b'\xff\xd8\xff', '.jpeg': b'\xff\xd8\xff', '.png': b'\x89PNG'}
CONTENT_TYPES = {'.pdf': 'application/pdf', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png'}

def one_month_after(d):
    y, m = (d.year + 1, 1) if d.month == 12 else (d.year, d.month + 1)
    return d.replace(year=y, month=m, day=min(d.day, calendar.monthrange(y, m)[1]))

def index(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        email = request.POST.get('email', '').strip().lower()
        password = request.POST.get('password', '')
        if 'register' in request.POST:
            try:
                validate_email(email)
                validate_password(password)
                if len(email) > 150:
                    raise ValidationError('Email is too long.')
                if User.objects.filter(username=email).exists():
                    raise ValidationError('This email is already registered. Please log in.')
                User.objects.create_user(email, email, password)
                messages.info(request, 'Account created. You can now log in.')
            except ValidationError as error:
                messages.info(request, ' '.join(error.messages))
        else:
            user = authenticate(request, username=email, password=password)
            if user:
                login(request, user)
                return redirect('dashboard')
            messages.info(request, 'Wrong email or password.')
        return redirect('index')
    return render(request, 'index.html')

def upload(request):
    f = request.FILES.get('file')
    doc_type = request.POST.get('doc_type')
    text = request.POST.get('expiry', '')
    try:
        expiry = parse_date(text) if text else None
    except ValueError:
        expiry = None
    if doc_type not in TYPES or not f or f.size > 2 * 1024 * 1024:
        return 'Choose a document type and a file up to 2 MB.'
    ext = '.' + f.name.rsplit('.', 1)[-1].lower()
    head = f.read(4)
    f.seek(0)
    if ext not in SIGNATURES or not head.startswith(SIGNATURES[ext]):
        return 'Only PDF, JPG and PNG files are allowed.'
    if text and not expiry:
        return 'Enter a valid expiry date.'
    Document.objects.create(user=request.user, doc_type=doc_type, original_name=f.name[-255:], file=f,
                            expiry_date=expiry, notify=bool(expiry and 'notify' in request.POST))
    return 'Document uploaded.'

@login_required
def dashboard(request):
    if request.method == 'POST':
        messages.info(request, upload(request))
        return redirect('dashboard')
    docs = Document.objects.filter(user=request.user).order_by(F('expiry_date').asc(nulls_last=True))
    today = timezone.localdate()
    soon = one_month_after(today)
    reminders = [d for d in docs if d.notify and d.expiry_date and d.expiry_date <= soon]
    return render(request, 'dashboard.html',
                  {'docs': docs, 'types': TYPES, 'reminders': reminders, 'today': today})

@login_required
def view_file(request, pk):
    doc = get_object_or_404(Document, pk=pk, user=request.user)
    ext = '.' + doc.file.name.rsplit('.', 1)[-1]
    try:
        handle = doc.file.open('rb')
    except FileNotFoundError:
        raise Http404
    response = FileResponse(handle, content_type=CONTENT_TYPES.get(ext))
    response['Cache-Control'] = 'no-store'
    return response

@require_POST
@login_required
def delete(request, pk):
    doc = get_object_or_404(Document, pk=pk, user=request.user)
    doc.file.delete(save=False)
    doc.delete()
    messages.info(request, 'Document deleted.')
    return redirect('dashboard')

@require_POST
def sign_out(request):
    logout(request)
    return redirect('index')
