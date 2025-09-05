from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Users(models.Model):   # Profile / Finance Info
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    account_balance = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    personal_info = models.TextField(blank=True, null=True)
    transaction_history = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.user.username


class Transaction(models.Model):
    username = models.ForeignKey(Users, related_name='transactions', on_delete=models.CASCADE)
    deposit_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    withdrawal_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    transfer_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    account_balance = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    created_at = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.user.username} - {self.created_at}"

class Budget(models.Model):
    user = models.ForeignKey(Users, related_name='budget', on_delete=models.CASCADE)
    month = models.DateField(default=timezone.now)
    goal_amount = models.DecimalField(max_digits=10, decimal_places=2)
    spent_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)

    def __str__(self):
        return f"{self.user.user.username} - {self.month.strftime('%B %Y')}"
    






"""
Work Done at the end of the day:-
Use an API (like Open Exchange Rates) to fetch live currency exchange rates.	
Allow users to see the equivalent of their balance in another currency.	
Budgeting: Allow users to set monthly budget goals and track their spending.	
Notifications with celery: Implement simple alerts for low balance or exceeded budget using smtplib to send email alerts. (Half)	

1st python manage.py runserver
2nd celery -A finance worker --loglevel=info --pool=solo
3rd redis-server

"""
