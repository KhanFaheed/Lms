from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import User
from .roles import assign_student_group


@receiver(post_save, sender=User)
def assign_default_student_group(sender, instance, created, **kwargs):
    """New non-staff users join Students. Staff/group membership is admin-managed."""
    if not created:
        return
    if instance.is_superuser or instance.is_staff:
        return
    assign_student_group(instance)
