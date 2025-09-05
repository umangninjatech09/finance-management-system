from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .models import User, Transaction
from .serializers import UserSerializer, TransactionSerializer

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


@api_view(['POST'])
def create_transaction(request, user_id):
    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        return Response({"error": "User not found"}, status=status.HTTP_404_NOT_FOUND)

    serializer = TransactionSerializer(data=request.data)
    if serializer.is_valid():
        transaction = serializer.save(username=user)
        
        if transaction.deposit_amount > 0:
            user.account_balance += transaction.deposit_amount
        

        if transaction.withdrawal_amount > 0:
            if user.account_balance < transaction.withdrawal_amount:
                transaction.delete()
                return Response({"error": "Insufficient balance"}, status=status.HTTP_400_BAD_REQUEST)
            user.account_balance -= transaction.withdrawal_amount

        if transaction.transfer_amount > 0:
            if user.account_balance < transaction.transfer_amount:
                transaction.delete()
                return Response({"error": "Insufficient balance"}, status=status.HTTP_400_BAD_REQUEST)
            user.account_balance -= transaction.transfer_amount
        
        user.save()

        transaction.account_balance = user.account_balance
        transaction.save()

        updated_serializer = TransactionSerializer(transaction)

        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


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
    

@api_view(['GET', 'PUT', 'DELETE'])
def transaction_detail(request, user_id, transaction_id):
    try:
        user = User.objects.get(id=user_id)
        transaction = user.transactions.get(id=transaction_id)
    except User.DoesNotExist:
        return Response({"error": "User not found"}, status=status.HTTP_404_NOT_FOUND)
    except Transaction.DoesNotExist:
        return Response({"error": "Transaction not found"}, status=status.HTTP_404_NOT_FOUND)

    # 📌 Get transaction
    if request.method == 'GET':
        serializer = TransactionSerializer(transaction)
        return Response(serializer.data, status=status.HTTP_200_OK)

    # 📌 Update transaction
    elif request.method == 'PUT':
        # Step 1: remove old effect
        user.account_balance -= transaction.deposit_amount
        user.account_balance += transaction.withdrawal_amount
        user.account_balance += transaction.transfer_amount

        serializer = TransactionSerializer(transaction, data=request.data)
        if serializer.is_valid():
            updated_transaction = serializer.save()

            # Step 2: apply new effect
            user.account_balance += updated_transaction.deposit_amount

            if updated_transaction.withdrawal_amount > 0:
                if user.account_balance < updated_transaction.withdrawal_amount:
                    return Response({"error": "Insufficient balance"}, status=status.HTTP_400_BAD_REQUEST)
                user.account_balance -= updated_transaction.withdrawal_amount

            if updated_transaction.transfer_amount > 0:
                if user.account_balance < updated_transaction.transfer_amount:
                    return Response({"error": "Insufficient balance"}, status=status.HTTP_400_BAD_REQUEST)
                user.account_balance -= updated_transaction.transfer_amount

            # Save everything
            user.save()
            updated_transaction.account_balance = user.account_balance
            updated_transaction.save()

            return Response(TransactionSerializer(updated_transaction).data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    # 📌 Delete transaction
    elif request.method == 'DELETE':
        # Revert the old effect
        user.account_balance -= transaction.deposit_amount
        user.account_balance += transaction.withdrawal_amount
        user.account_balance += transaction.transfer_amount
        user.save()

        transaction.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
