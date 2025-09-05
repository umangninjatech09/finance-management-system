from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework import status
from .models import Users, Transaction
from .serializers import UsersSerializer, TransactionSerializer, RegisterSerializer
import csv
import os
from django.http import HttpResponse
import requests


@api_view(['POST'])
@permission_classes([AllowAny])  # Anyone can register
def register_user(request):
    serializer = RegisterSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response({"message": "User created successfully"}, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

#User API Views
@api_view(['GET'])
def get_user(request):
    users = Users.objects.all()
    serializer = UsersSerializer(users, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)
    

# @api_view(['POST'])
# def create_user(request):
#     serializer = UsersSerializer(data=request.data)
#     if serializer.is_valid():
#         serializer.save()
#         return Response(serializer.data, status=status.HTTP_201_CREATED)
#     return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([IsAuthenticated])  
def user_detail(request, user_id):
    try:
        user_profile = Users.objects.get(id=user_id)
    except Users.DoesNotExist:
        return Response({"error": "User not found"}, status=status.HTTP_404_NOT_FOUND)

    serializer = UsersSerializer(user_profile)
    return Response(serializer.data, status=status.HTTP_200_OK)

@api_view(['PUT'])
@permission_classes([AllowAny])
def update_user(request, user_id):
    try:
        user_profile = Users.objects.get(id=user_id)
    except Users.DoesNotExist:
        return Response({"error": "User not found"}, status=status.HTTP_404_NOT_FOUND)

    serializer = UsersSerializer(user_profile, data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['DELETE'])
@permission_classes([AllowAny])
def delete_user(request, user_id):
    try:
        user_profile = Users.objects.get(id=user_id)
    except Users.DoesNotExist:
        return Response({"error": "User not found"}, status=status.HTTP_404_NOT_FOUND)

    user_profile.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)

# @api_view(['GET', 'PUT', 'DELETE'])
# def user_detail(request, user_id):
#     try:
#         user = Users.objects.get(id=user_id)
#     except Users.DoesNotExist:
#         return Response({"error": "User not found"}, status=status.HTTP_404_NOT_FOUND)

#     if request.method == 'GET':
#         serializer = UsersSerializer(user)
#         return Response(serializer.data, status=status.HTTP_200_OK)

#     elif request.method == 'PUT':
#         serializer = UsersSerializer(user, data=request.data)
#         if serializer.is_valid():
#             serializer.save()
#             return Response(serializer.data, status=status.HTTP_200_OK)
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

#     elif request.method == 'DELETE':
#         user.delete()
#         return Response(status=status.HTTP_204_NO_CONTENT)  
    

# Transaction API Views
# @api_view(['GET'])
# @permission_classes([AllowAny])
# def get_transactions(request):
#     transactions = Transaction.objects.all()
#     serializer = TransactionSerializer(transactions, many=True)
#     return Response(serializer.data, status=status.HTTP_200_OK)




@api_view(['GET'])
@permission_classes([AllowAny])
def get_transactions(request):
    if request.user and request.user.is_authenticated:
        try:
            user_profile = Users.objects.get(user=request.user)
        except Users.DoesNotExist:
            return Response({"error": "User profile not found"}, status=404)
        transactions = Transaction.objects.filter(username=user_profile)
    else:
        transactions = Transaction.objects.all()
    
    # Filter by date
    start_date = request.GET.get('start_date')  
    end_date = request.GET.get('end_date')     
    if start_date:
        transactions = transactions.filter(created_at__gte=start_date)
    if end_date:
        transactions = transactions.filter(created_at__lte=end_date)

    # Filter by type
    transaction_type = request.GET.get('type')
    if transaction_type == 'deposit':
        transactions = transactions.filter(deposit_amount__gt=0)
    elif transaction_type == 'withdrawal':
        transactions = transactions.filter(withdrawal_amount__gt=0)
    elif transaction_type == 'transfer':
        transactions = transactions.filter(transfer_amount__gt=0)

    serializer = TransactionSerializer(transactions, many=True)
    return Response(serializer.data)



@api_view(['POST'])
def create_transaction(request, user_id):
    try:
        user = Users.objects.get(id=user_id)
    except Users.DoesNotExist:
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

        # updated_serializer = TransactionSerializer(transaction)

        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)



@api_view(['PUT'])
def update_transaction(request, user_id, transaction_id):
    try:
        user = Users.objects.get(id=user_id)
        transaction = user.transactions.get(id=transaction_id)
    except Users.DoesNotExist:
        return Response({"error": "User not found"}, status=status.HTTP_404_NOT_FOUND)
    except Transaction.DoesNotExist:
        return Response({"error": "Transaction not found"}, status=status.HTTP_404_NOT_FOUND)

    serializer = TransactionSerializer(transaction, data=request.data, partial=True)
    if serializer.is_valid():
        # Remove old transaction effect
        user.account_balance -= transaction.deposit_amount
        user.account_balance += transaction.withdrawal_amount
        user.account_balance += transaction.transfer_amount

        updated_transaction = serializer.save()

        # Apply new transaction effect
        if updated_transaction.deposit_amount > 0:
            user.account_balance += updated_transaction.deposit_amount

        if updated_transaction.withdrawal_amount > 0:
            if user.account_balance < updated_transaction.withdrawal_amount:
                return Response({"error": "Insufficient balance"}, status=status.HTTP_400_BAD_REQUEST)
            user.account_balance -= updated_transaction.withdrawal_amount

        if updated_transaction.transfer_amount > 0:
            if user.account_balance < updated_transaction.transfer_amount:
                return Response({"error": "Insufficient balance"}, status=status.HTTP_400_BAD_REQUEST)
            user.account_balance -= updated_transaction.transfer_amount

        user.save()

        updated_transaction.account_balance = user.account_balance
        updated_transaction.save()

        return Response(TransactionSerializer(updated_transaction).data, status=status.HTTP_200_OK)

    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['DELETE'])
def delete_transaction(request, user_id, transaction_id):
    try:
        user = Users.objects.get(id=user_id)
        transaction = user.transactions.get(id=transaction_id)
    except Users.DoesNotExist:
        return Response({"error": "User not found"}, status=status.HTTP_404_NOT_FOUND)
    except Transaction.DoesNotExist:
        return Response({"error": "Transaction not found"}, status=status.HTTP_404_NOT_FOUND)

    # Adjust the user's account balance
    user.account_balance -= transaction.deposit_amount
    user.account_balance += transaction.withdrawal_amount
    user.account_balance += transaction.transfer_amount
    user.save()

    transaction.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)
    




def save_transactions_to_csv():
    folder_path = r"D:\Finance management system"  # Folder to save
    file_path = os.path.join(folder_path, "Transactions.csv")
    os.makedirs(folder_path, exist_ok=True)

    with open(file_path, mode='w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(['Transaction ID', 'User', 'Deposit', 'Withdrawal', 'Transfer', 'Balance', 'Created At'])
        transactions = Transaction.objects.all().order_by('created_at')
        for tx in transactions:
            writer.writerow([
                tx.id,
                tx.username.user.username,
                tx.deposit_amount,
                tx.withdrawal_amount,
                tx.transfer_amount,
                tx.account_balance,
                tx.created_at,
            ])
    return file_path

# Optional view to trigger from browser
def export_csv_view(request):
    file_path = save_transactions_to_csv()
    return HttpResponse(f"Transactions saved successfully at: {file_path}")




# # Currency Conversion

# API_KEY = "b6aa1525fb15edf46f842b57"  
# BASE_URL = "https://v6.exchangerate-api.com/v6"

# @api_view(['GET'])
# @permission_classes([IsAuthenticated])
# def convert_balance(request):
#     target_currency = request.GET.get('currency', 'USD').upper()

#     try:
#         user_profile = Users.objects.get(user=request.user)
#     except Users.DoesNotExist:
#         return Response({"error": "User profile not found"}, status=404)

#     url = f"{BASE_URL}/{API_KEY}/latest/USD"  # USD as base
#     response = requests.get(url)
#     if response.status_code != 200:
#         return Response({"error": "Failed to fetch exchange rates"}, status=500)

#     data = response.json()
#     rates = data.get("conversion_rates", {})
#     if target_currency not in rates:
#         return Response({"error": "Invalid target currency"}, status=400)

#     converted_balance = float(user_profile.account_balance) * rates[target_currency]

#     return Response({
#         "original_balance": user_profile.account_balance,
#         "currency": target_currency,
#         "converted_balance": round(converted_balance, 2)
#     })



# # Currency Conversion 

# API_KEY = "b6aa1525fb15edf46f842b57"
# BASE_URL = "https://v6.exchangerate-api.com/v6"

# @api_view(['GET'])
# @permission_classes([IsAuthenticated])
# def convert_balance(request):
#     # Default target currency is USD
#     target_currency = request.GET.get('currency', 'USD').upper()

#     # Get user profile
#     user_profile = Users.objects.filter(user=request.user).first()
#     if not user_profile:
#         return Response({"error": "User profile not found"}, status=404)

#     # Call exchange rate API
#     url = f"{BASE_URL}/{API_KEY}/latest/USD"
#     data = requests.get(url).json()

#     # Get conversion rate
#     rates = data.get("conversion_rates", {})
#     rate = rates.get(target_currency)
#     if not rate:
#         return Response({"error": "Invalid target currency"}, status=400)

#     # Convert balance
#     converted = float(user_profile.account_balance) * rate

#     return Response({
#         "original_balance": user_profile.account_balance,
#         "currency": target_currency,
#         "converted_balance": round(converted, 2)
#     })
