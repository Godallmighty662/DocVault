import uuid
from pathlib import Path
from django.conf import settings
from django.db import models

# type: (renewal/update website, note)
TYPES = {
    'Aadhaar Card': ('https://myaadhaar.uidai.gov.in/', 'Does not normally expire; update details here.'),
    'PAN Card': ('https://www.protean-tinpan.com/', 'Does not expire; correction or reprint.'),
    'Driving Licence': ('https://parivahan.gov.in/', 'Renew on Parivahan.'),
    'Passport': ('https://www.passportindia.gov.in/', 'Re-issue on Passport Seva.'),
    'Ration Card': ('https://nfsa.gov.in/', 'Rules differ by state.'),
}

def random_name(instance, filename):
    return uuid.uuid4().hex + Path(filename).suffix.lower()

class Document(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    doc_type = models.CharField(max_length=30, choices=[(t, t) for t in TYPES])
    original_name = models.CharField(max_length=255)
    file = models.FileField(upload_to=random_name)
    expiry_date = models.DateField(null=True, blank=True)
    notify = models.BooleanField(default=False)
    reminded_at = models.DateTimeField(null=True, blank=True)

    @property
    def url(self):
        return TYPES[self.doc_type][0]

    @property
    def note(self):
        return TYPES[self.doc_type][1]
