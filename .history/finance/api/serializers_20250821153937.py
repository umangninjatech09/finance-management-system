from rest_framework import serializers
from .models import Users, Transaction, Budget
from django.contrib.auth.models import User


class TransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transaction
        fields = ['id', 'user', 'deposit_amount', 'withdrawal_amount', 'transfer_amount', 'account_balance', 'created_at']
        read_only_fields = ['username', 'account_balance', 'created_at']

    def validate(self, data):
        deposit = data.get('deposit_amount', 0) or 0
        withdrawal = data.get('withdrawal_amount', 0) or 0
        transfer = data.get('transfer_amount', 0) or 0

        # ✅ Rule 1: At least one action
        if deposit <= 0 and withdrawal <= 0 and transfer <= 0:
            raise serializers.ValidationError(
                "You must provide a positive deposit, withdrawal, or transfer amount."
            )

        # ✅ Rule 2: No negative values
        if deposit < 0 or withdrawal < 0 or transfer < 0:
            raise serializers.ValidationError(
                "Amounts cannot be negative."
            )

        # ✅ Rule 3: Check balance (if withdrawal or transfer)
        user = data.get('user')
        if user and (withdrawal > 0 or transfer > 0):
            if user.users.account_balance < (withdrawal + transfer):  
                raise serializers.ValidationError(
                    "Insufficient balance for withdrawal/transfer."
                )

        return data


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



class RegisterSerializer(serializers.ModelSerializer):
    """ For registering new users with password """
    class Meta:
        model = User
        fields = ('username', 'email', 'password')
        extra_kwargs = {"password": {"write_only": True}}

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data["username"],
            email=validated_data["email"],
            password=validated_data["password"],
        )
        Users.objects.create(user=user)  # Create finance profile
        return user
    
    def update(self, instance, validated_data):
        # Handle password properly (hashing)
        password = validated_data.pop("password", None)

        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        if password:
            instance.set_password(password)

        instance.save()
        return instance
    

class BudgetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Budget
        fields = ['id', 'user', 'month', 'goal_amount', 'spent_amount']
        read_only_fields = ['spent_amount', 'user']
