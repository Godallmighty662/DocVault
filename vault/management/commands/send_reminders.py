from django.conf import settings
from django.core.mail import send_mail
from django.core.management.base import BaseCommand
from django.utils import timezone
from vault.models import Document
from vault.views import one_month_after

class Command(BaseCommand):
    def handle(self, *args, **options):
        today = timezone.localdate()
        for d in Document.objects.filter(notify=True, reminded_at=None,
                expiry_date__range=(today, one_month_after(today))).select_related('user'):
            try:
                send_mail('DocSafe expiry reminder',
                          f'Your {d.doc_type} expires on {d.expiry_date:%d-%m-%Y}.\nRenew or learn more: {d.url}',
                          settings.DEFAULT_FROM_EMAIL, [d.user.email])
            except OSError as error:
                self.stderr.write(f'Mail failed for {d.user.email}: {error}')
                continue
            d.reminded_at = timezone.now()
            d.save(update_fields=['reminded_at'])
            self.stdout.write(f'Sent to {d.user.email}')
