from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.core.exceptions import ValidationError


class Users(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    account_balance = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    personal_info = models.TextField(blank=True, null=True)
    transaction_history = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.user.username


class Transaction(models.Model):
    user = models.ForeignKey(Users, related_name='transactions', on_delete=models.CASCADE)
    deposit_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    withdrawal_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    transfer_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    account_balance = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    created_at = models.DateField(auto_now_add=True)

   def clean(self):
        if self.deposit_amount < 0 or self.withdrawal_amount < 0 or self.transfer_amount < 0:
            raise ValidationError("Transaction amounts cannot be negative")

    def save(self, *args, **kwargs):
        self.full_clean()  # ensures clean() is called
        super().save(*args, **kwargs)
        

class Budget(models.Model):
    user = models.ForeignKey(Users, related_name='budget', on_delete=models.CASCADE)
    month = models.DateField(default=timezone.now)
    goal_amount = models.DecimalField(max_digits=10, decimal_places=2)
    spent_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)

   
    






"""
1st python manage.py runserver
2nd celery -A finance worker --loglevel=info --pool=solo
3rd redis-server
explain the code line by line with proper explanation
"""
