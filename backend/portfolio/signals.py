from django.core.mail import mail_admins
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Comment


@receiver(post_save, sender=Comment)
def notify_pending_comment(sender, instance, created, **kwargs):
    if created and not instance.is_approved:
        mail_admins(
            "New comment awaiting approval",
            f"{instance.name} commented on {instance.post.title}.",
            fail_silently=True,
        )
