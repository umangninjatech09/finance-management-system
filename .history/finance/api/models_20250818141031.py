from django.db import models
from django.utils import timezone

class User(models.Model):
    username = models.CharField(max_length=150, unique=True)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=128)
    account_balance = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    transaction_history = models.TextField(blank=True, null=True)
    personal_info = models.TextField(blank=True, null=True)

class Transaction(models.Model):
    username = models.ForeignKey(User, related_name='transactions', on_delete=models.CASCADE)
    deposit_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    withdrawal_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    transfer_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    account_balance = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    created_at = models.DateTimeField(default=timezone.now)

    