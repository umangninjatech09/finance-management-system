from rest_framework import serializers
from .models import Users, Transaction
from django.contrib.auth.models import User


class TransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transaction
        fields = "__all__"


class UsersSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)
    email = serializers.EmailField(source="user.email", read_only=True)
    transaction_history = serializers.SerializerMethodField()  

    class Meta:
        model = Users
        fields = (
            'id', 'username', 'email', 'account_balance', 
            'personal_info', 'transaction_history'
        )

    def get_transaction_history(self, obj):
        transactions = obj.transactions.all().order_by('created_at')
        return TransactionSerializer(transactions, many=True).data



