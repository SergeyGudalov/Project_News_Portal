from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings

from .models import Post


@receiver(post_save, sender=Post)
def send_notification(sender, instance, created, **kwargs):
    if created:
        for category in instance.categories.all():
            for user in category.subscribers.all():
                if user.email:
                    html_content = render_to_string(
                        'post_created_email.html',
                        {'post': instance, 'user': user}
                    )
                    msg = EmailMultiAlternatives(
                        subject=instance.title,
                        body=(
                            f"Приветствую, {user.username}!"
                            "В твоей понравившейся категории появилась новость."
                        ),
                        from_email=settings.DEFAULT_FROM_EMAIL,
                        to=[user.email]
                    )

                    msg.attach_alternative(html_content, "text/html")
                    msg.send()

