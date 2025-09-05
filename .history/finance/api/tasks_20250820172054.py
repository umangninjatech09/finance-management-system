from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings

@shared_task
def send_budget_alert_email(to_email, username, month, spent, goal):
    subject = f"⚠️ Budget Exceeded for {month}"
    message = (
        f"Hello {username},\n\n"
        f"You have exceeded your budget for {month}.\n\n"
        f"Goal Amount: {goal}\n"
        f"Spent Amount: {spent}\n\n"
        f"Please review your spending."
    )

    send_mail(
        subject,
        message,
        settings.DEFAULT_FROM_EMAIL,
        [to_email],
        fail_silently=False,
    )
    return f"Email sent to {to_email}"
