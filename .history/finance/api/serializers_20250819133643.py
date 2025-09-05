from rest_framework import serializers
from .models import Client, Transaction

class TransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transaction
        fields = "__all__"


class ClientSerializer(serializers.ModelSerializer):
    transaction_history = serializers.SerializerMethodField()  

    class Meta:
        model = Client
        fields = (
            'id', 'username', 'email', 'password', 'account_balance', 
            'personal_info', 'transaction_history'
        )

    def get_transaction_history(self, obj):
        transactions = obj.transactions.all().order_by('created_at')
        return TransactionSerializer(transactions, many=True).data
