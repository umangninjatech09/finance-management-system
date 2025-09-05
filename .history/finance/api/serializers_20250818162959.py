from rest_framework import serializers
from .models import User, Transaction

class TransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transaction
        fields = "__all__"

        
class UserSerializer(serializers.ModelSerializer):

    class Meta:
        model = User
        fields = "__all__"
    transaction_history = serializers.SerializerMethodField()  

    def get_transaction_history(self, obj):
        transactions = obj.transactions.all().order_by('created_at')
        return TransactionSerializer(transactions, many=True).data
