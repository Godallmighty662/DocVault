from datetime import timedelta
from django.contrib.auth.models import User
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.utils import timezone
from vault.models import TYPES, Document

class Command(BaseCommand):
    def handle(self, *args, **options):
        email = 'demo@example.com'
        for old in Document.objects.filter(user__username=email):
            old.file.delete(save=False)
        User.objects.filter(username=email).delete()
        user = User.objects.create_user(email, email, 'Demo@1234')
        today = timezone.localdate()
        days = {'Driving Licence': 20, 'Passport': 1095, 'Ration Card': -10}
        for t in TYPES:
            expiry = today + timedelta(days[t]) if t in days else None
            name = f"sample_{t.split()[0].lower()}.pdf"
            Document.objects.create(user=user, doc_type=t, original_name=name, expiry_date=expiry,
                notify=bool(expiry), file=ContentFile(minimal_pdf(t), name=name))
        self.stdout.write('Demo login: demo@example.com / Demo@1234')

def minimal_pdf(title):
    text = f'BT /F1 18 Tf 50 750 Td (SAMPLE {title} - NOT REAL) Tj ET'
    objs = ['<</Type/Catalog/Pages 2 0 R>>', '<</Type/Pages/Kids[3 0 R]/Count 1>>',
            '<</Type/Page/Parent 2 0 R/MediaBox[0 0 595 842]/Resources<</Font<</F1 4 0 R>>>>/Contents 5 0 R>>',
            '<</Type/Font/Subtype/Type1/BaseFont/Helvetica>>',
            f'<</Length {len(text)}>>stream\n{text}\nendstream']
    out, offsets = '%PDF-1.4\n', []
    for i, obj in enumerate(objs, 1):
        offsets.append(len(out))
        out += f'{i} 0 obj\n{obj}\nendobj\n'
    start = len(out)
    out += 'xref\n0 6\n0000000000 65535 f \n' + ''.join(f'{o:010d} 00000 n \n' for o in offsets)
    return (out + f'trailer\n<</Size 6/Root 1 0 R>>\nstartxref\n{start}\n%%EOF').encode()
