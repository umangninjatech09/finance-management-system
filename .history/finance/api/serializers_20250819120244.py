from rest_framework import serializers
from .models import User, Transaction

class TransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transaction
        fields = "__all__"


class UserSerializer(serializers.ModelSerializer):
    transaction_history = serializers.SerializerMethodField()  

    class Meta:
        model = User
        fields = (
            'id', 'username', 'email', 'password', 'account_balance', 
            'personal_info', 'transaction_history'
        )
    
    # def create(self, validated_data):
    #     # Use create_user() so password is hashed
    #     user = User.objects.create_user(
    #         username=validated_data['username'],
    #         email=validated_data.get('email'),
    #         password=validated_data['password']
    #     )
    #     # Handle any extra fields if your User model has them
    #     user.account_balance = validated_data.get('account_balance', 0)
    #     user.personal_info = validated_data.get('personal_info', "")
    #     user.save()
    #     return user

    def get_transaction_history(self, obj):
        transactions = obj.transactions.all().order_by('created_at')
        return TransactionSerializer(transactions, many=True).data
