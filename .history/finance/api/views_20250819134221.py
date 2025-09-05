from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework import status
from .models import Userss, Transaction
from .serializers import UserssSerializer, TransactionSerializer
import csv
import os
from django.http import HttpResponse
from rest_framework_simplejwt.tokens import RefreshToken




#Users API Views
@api_view(['GET'])
@permission_classes([AllowAny]) 
def get_Users(request):
    Userss = Userss.objects.all()
    serializer = ClientSerializer(Userss, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)
    

@api_view(['POST'])
def create_Users(request):
    serializer = ClientSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'PUT', 'DELETE'])
@permission_classes([AllowAny]) 
def Users_detail(request, Users_id):
    try:
        Users = Users.objects.get(id=Users_id)
    except Users.DoesNotExist:
        return Response({"error": "Users not found"}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        serializer = UsersSerializer(Users)
        return Response(serializer.data, status=status.HTTP_200_OK)

    elif request.method == 'PUT':
        serializer = UsersSerializer(Users, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == 'DELETE':
        Users.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)  
    

# Transaction API Views
@api_view(['GET'])
@permission_classes([AllowAny]) 
def get_transactions(request):
    transactions = Transaction.objects.all()
    serializer = TransactionSerializer(transactions, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['POST'])
def create_transaction(request, Users_id):
    try:
        Users = Users.objects.get(id=Users_id)
    except Users.DoesNotExist:
        return Response({"error": "Users not found"}, status=status.HTTP_404_NOT_FOUND)

    serializer = TransactionSerializer(data=request.data)
    if serializer.is_valid():
        transaction = serializer.save(Usersname=Users)
        
        if transaction.deposit_amount > 0:
            Users.account_balance += transaction.deposit_amount
        

        if transaction.withdrawal_amount > 0:
            if Users.account_balance < transaction.withdrawal_amount:
                transaction.delete()
                return Response({"error": "Insufficient balance"}, status=status.HTTP_400_BAD_REQUEST)
            Users.account_balance -= transaction.withdrawal_amount

        if transaction.transfer_amount > 0:
            if Users.account_balance < transaction.transfer_amount:
                transaction.delete()
                return Response({"error": "Insufficient balance"}, status=status.HTTP_400_BAD_REQUEST)
            Users.account_balance -= transaction.transfer_amount
        
        Users.save()

        transaction.account_balance = Users.account_balance
        transaction.save()

        updated_serializer = TransactionSerializer(transaction)

        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)



@api_view(['PUT'])
def update_transaction(request, Users_id, transaction_id):
    try:
        Users = Users.objects.get(id=Users_id)
        transaction = Users.transactions.get(id=transaction_id)
    except Users.DoesNotExist:
        return Response({"error": "Users not found"}, status=status.HTTP_404_NOT_FOUND)
    except Transaction.DoesNotExist:
        return Response({"error": "Transaction not found"}, status=status.HTTP_404_NOT_FOUND)

    serializer = TransactionSerializer(transaction, data=request.data)
    if serializer.is_valid():
        # Remove old transaction effect
        Users.account_balance -= transaction.deposit_amount
        Users.account_balance += transaction.withdrawal_amount
        Users.account_balance += transaction.transfer_amount

        updated_transaction = serializer.save()

        # Apply new transaction effect
        if updated_transaction.deposit_amount > 0:
            Users.account_balance += updated_transaction.deposit_amount

        if updated_transaction.withdrawal_amount > 0:
            if Users.account_balance < updated_transaction.withdrawal_amount:
                return Response({"error": "Insufficient balance"}, status=status.HTTP_400_BAD_REQUEST)
            Users.account_balance -= updated_transaction.withdrawal_amount

        if updated_transaction.transfer_amount > 0:
            if Users.account_balance < updated_transaction.transfer_amount:
                return Response({"error": "Insufficient balance"}, status=status.HTTP_400_BAD_REQUEST)
            Users.account_balance -= updated_transaction.transfer_amount

        Users.save()

        updated_transaction.account_balance = Users.account_balance
        updated_transaction.save()

        return Response(TransactionSerializer(updated_transaction).data, status=status.HTTP_200_OK)

    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['DELETE'])
def delete_transaction(request, Users_id, transaction_id):
    try:
        Users = Users.objects.get(id=Users_id)
        transaction = Users.transactions.get(id=transaction_id)
    except Users.DoesNotExist:
        return Response({"error": "Users not found"}, status=status.HTTP_404_NOT_FOUND)
    except Transaction.DoesNotExist:
        return Response({"error": "Transaction not found"}, status=status.HTTP_404_NOT_FOUND)

    # Adjust the Users's account balance
    Users.account_balance -= transaction.deposit_amount
    Users.account_balance += transaction.withdrawal_amount
    Users.account_balance += transaction.transfer_amount
    Users.save()

    transaction.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)
    




def save_transactions_to_csv():
    folder_path = r"D:\Finance management system"  # Folder to save
    file_path = os.path.join(folder_path, "Transactions.csv")
    os.makedirs(folder_path, exist_ok=True)

    with open(file_path, mode='w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(['Transaction ID', 'Users', 'Deposit', 'Withdrawal', 'Transfer', 'Balance', 'Created At'])
        transactions = Transaction.objects.all().order_by('created_at')
        for tx in transactions:
            writer.writerow([
                tx.id,
                tx.Usersname.Usersname,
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

@api_view(['POST'])
def login_Users(request):
    Usersname = request.data.get("Usersname")
    password = request.data.get("password")

    try:
        Users = Users.objects.get(Usersname=Usersname, password=password)  # plain text match
    except Userss.DoesNotExist:
        return Response({"error": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)

    refresh = RefreshToken.for_Users(Users)
    return Response({
        "refresh": str(refresh),
        "access": str(refresh.access_token),
    }, status=status.HTTP_200_OK)