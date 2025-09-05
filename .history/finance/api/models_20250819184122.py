# from django.db import models


# class Users(models.Model):
#     username = models.CharField(max_length=150, unique=True)
#     email = models.EmailField(unique=True)
#     account_balance = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
#     personal_info = models.TextField(blank=True, null=True)
#     transaction_history = models.TextField(blank=True, null=True)

# class Transaction(models.Model):
#     username = models.ForeignKey(Users, related_name='transactions', on_delete=models.CASCADE)
#     deposit_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
#     withdrawal_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
#     transfer_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
#     account_balance = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
#     created_at = models.DateField(auto_now_add=True)


from django.db import models
from django.contrib.auth.models import User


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


'''
Work Done at the end of the day:-
Filters: Users should be able to filter their transaction history by date, amount, or type.	
JWT Authentication	
Handle invalid inputs (e.g., trying to withdraw more than the available balance).
Ensure proper input validation (e.g., check for valid currency format, dates).
Use an API (like Open Exchange Rates) to fetch live currency exchange rates.(Half Done)	
'''