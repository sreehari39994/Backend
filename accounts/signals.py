from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from django.db import transaction

from .models import Face_Encode, Face_Verification


def _update_total_kyc():
    stats, _ = Face_Verification.objects.get_or_create(id=1)
    stats.total_kyc_in_database = Face_Encode.objects.count()
    stats.save(update_fields=["total_kyc_in_database"])


@receiver(post_save, sender=Face_Encode)
def face_encode_saved(sender, instance, **kwargs):
    transaction.on_commit(_update_total_kyc)


@receiver(post_delete, sender=Face_Encode)
def face_encode_deleted(sender, instance, **kwargs):
    transaction.on_commit(_update_total_kyc)