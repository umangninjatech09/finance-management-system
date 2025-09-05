from rest_framework import serializers
from .models import User, Transaction

class UserSerializer(serializers.ModelSerializer):
        transaction_history = serializers.SerializerMethodField()  # <- add this

    class Meta:
        model = User
        fields = "__all__"

    def get_transaction_history(self, obj):
        transactions = obj.transactions.all().order_by('created_at')
        return TransactionSerializer(transactions, many=True).data

class TransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transaction
        fields = "__all__"