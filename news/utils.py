from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string




def send_category_notification(post):
    subscribers = {}

    for category in post.categoires.all():
        for user in category.subscribers.all():
            subscribers[user.pk] = user

    for user in subscribers.values():
        if not user.email:
            continue

        html_content = render_to_string(
            'post_created_email.html',
            {
                'post': post,
                'user': user,
            }
        )

        msg = EmailMultiAlternatives(
            subject=post.title,
            body=(
                f"Здравствуй, {user.username}. "
                f"Новая статья в твоём любимом разделе!"
            ),
            from_email='serggudalov@ya.ru',
            to=[user.email],
        )
    msg.attach_alternative(html_content, "text/html")
    msg.send()
