from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .models import User, Transaction
from .serializers import UserSerializer, TransactionSerializer
from decimal import Decimal

#User API Views
@api_view(['GET'])
def get_user(request):
    users = User.objects.all()
    serializer = UserSerializer(users, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)
    

@api_view(['POST'])
def create_user(request):
    serializer = UserSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET', 'PUT', 'DELETE'])
def user_detail(request, user_id):
    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        return Response({"error": "User not found"}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        serializer = UserSerializer(user)
        return Response(serializer.data, status=status.HTTP_200_OK)

    elif request.method == 'PUT':
        serializer = UserSerializer(user, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == 'DELETE':
        user.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)  
    

# Transaction API Views
@api_view(['GET'])
def get_transactions(request):
    transactions = Transaction.objects.all()
    serializer = TransactionSerializer(transactions, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)


# @api_view(['POST'])
# def create_transaction(request, user_id):
#     try:
#         user = User.objects.get(id=user_id)
#     except User.DoesNotExist:
#         return Response({"error": "User not found"}, status=status.HTTP_404_NOT_FOUND)

#     serializer = TransactionSerializer(data=request.data)
#     if serializer.is_valid():
#         serializer.save(username=user)
#         return Response(serializer.data, status=status.HTTP_201_CREATED)
#     return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# @api_view(['POST'])
# def create_transaction(request, user_id):
#     try:
#         user = User.objects.get(id=user_id)
#     except User.DoesNotExist:
#         return Response({"error": "User not found"}, status=status.HTTP_404_NOT_FOUND)

#     serializer = TransactionSerializer(data=request.data)
#     if serializer.is_valid():
#         transaction = serializer.save(username=user)
        
#         if transaction.deposit_amount > 0:
#             user.account_balance += transaction.deposit_amount
        

#         if transaction.withdrawal_amount > 0:
#             if user.account_balance < transaction.withdrawal_amount:
#                 transaction.delete()
#                 return Response({"error": "Insufficient balance"}, status=status.HTTP_400_BAD_REQUEST)
#             user.account_balance -= transaction.withdrawal_amount

#         if transaction.transfer_amount > 0:
#             if user.account_balance < transaction.transfer_amount:
#                 transaction.delete()
#                 return Response({"error": "Insufficient balance"}, status=status.HTTP_400_BAD_REQUEST)
#             user.account_balance -= transaction.transfer_amount
        
#         user.save()

#         transaction.account_balance = user.account_balance
#         transaction.save()

#         updated_serializer = TransactionSerializer(transaction)

#         return Response(serializer.data, status=status.HTTP_201_CREATED)
#     return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# @api_view(['GET', 'PUT', 'DELETE'])
# def transaction_detail(request, user_id, transaction_id):
#     try:
#         user = User.objects.get(id=user_id)
#         transaction = user.transactions.get(id=transaction_id)
#     except User.DoesNotExist:
#         return Response({"error": "User not found"}, status=status.HTTP_404_NOT_FOUND)
#     except Transaction.DoesNotExist:
#         return Response({"error": "Transaction not found"}, status=status.HTTP_404_NOT_FOUND)

#     if request.method == 'GET':
#         serializer = TransactionSerializer(transaction)
#         return Response(serializer.data, status=status.HTTP_200_OK)

#     elif request.method == 'PUT':
#         serializer = TransactionSerializer(transaction, data=request.data)
#         if serializer.is_valid():
#             serializer.save()
#             return Response(serializer.data, status=status.HTTP_200_OK)
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

#     elif request.method == 'DELETE':
#         transaction.delete()
#         return Response(status=status.HTTP_204_NO_CONTENT)
    

@api_view(['POST'])
def create_transaction(request, user_id):
    user = User.objects.get(id=user_id)

    # Only take the transaction amounts
    deposit = request.data.get('deposit_amount', 0)
    withdrawal = request.data.get('withdrawal_amount', 0)
    transfer = request.data.get('transfer_amount', 0)

    # Check balance
    if user.account_balance + deposit < withdrawal + transfer:
        return Response({"error": "Insufficient balance"}, status=400)

    # Update user balance
    user.account_balance += deposit - withdrawal - transfer
    user.save()

    # Create transaction
    tx = Transaction.objects.create(
        username=user,  # set FK here
        deposit_amount=deposit,
        withdrawal_amount=withdrawal,
        transfer_amount=transfer,
        account_balance=user.account_balance
    )

    return Response({
        "transaction": {
            "deposit": tx.deposit_amount,
            "withdrawal": tx.withdrawal_amount,
            "transfer": tx.transfer_amount,
            "balance": tx.account_balance
        }
    }, status=201)



@api_view(['PUT'])
def update_transaction(request, user_id, tx_id):
    user = User.objects.get(id=user_id)
    tx = Transaction.objects.get(id=tx_id)

    # Calculate balance without old transaction
    user.account_balance -= (tx.deposit_amount - tx.withdrawal_amount - tx.transfer_amount)

    # New values
    deposit = request.data.get("deposit_amount", tx.deposit_amount)
    withdrawal = request.data.get("withdrawal_amount", tx.withdrawal_amount)
    transfer = request.data.get("transfer_amount", tx.transfer_amount)

    # Check if balance is enough
    if user.account_balance + deposit - withdrawal - transfer < 0:
        return Response({"error": "Insufficient balance"}, status=400)

    # Apply new transaction
    user.account_balance += deposit - withdrawal - transfer
    user.save()

    # Update transaction
    tx.deposit_amount = deposit
    tx.withdrawal_amount = withdrawal
    tx.transfer_amount = transfer
    tx.account_balance = user.account_balance
    tx.save()

    return Response({
        "transaction": {
            "deposit": tx.deposit_amount,
            "withdrawal": tx.withdrawal_amount,
            "transfer": tx.transfer_amount,
            "balance": tx.account_balance
        }
    })
