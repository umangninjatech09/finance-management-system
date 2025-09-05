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

# @api_view(['POST'])
# def create_transaction(request, user_id):
#     try:
#         user = User.objects.get(id=user_id)
#     except User.DoesNotExist:
#         return Response({"error": "User not found"}, status=status.HTTP_404_NOT_FOUND)

#     serializer = TransactionSerializer(data=request.data)
#     if serializer.is_valid():
#         transaction = serializer.save(username=user)

#         # --- Balance update logic ---
#         if transaction.deposit_amount > 0:
#             user.account_balance += transaction.deposit_amount

#         if transaction.withdrawal_amount > 0:
#             if user.account_balance < transaction.withdrawal_amount:
#                 transaction.delete()  # rollback
#                 return Response({"error": "Insufficient balance"}, status=status.HTTP_400_BAD_REQUEST)
#             user.account_balance -= transaction.withdrawal_amount

#         if transaction.transfer_amount > 0:
#             if user.account_balance < transaction.transfer_amount:
#                 transaction.delete()  # rollback
#                 return Response({"error": "Insufficient balance"}, status=status.HTTP_400_BAD_REQUEST)
#             user.account_balance -= transaction.transfer_amount
#             # ⚡ Optional: Add receiver logic here

#         # Save updated balance
#         user.save()

#         # Update transaction with new balance
#         transaction.account_balance = user.account_balance
#         transaction.save()

#         return Response(TransactionSerializer(transaction).data, status=status.HTTP_201_CREATED)

#     return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
