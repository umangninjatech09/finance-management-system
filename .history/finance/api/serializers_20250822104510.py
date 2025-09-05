from rest_framework import serializers
from .models import Users, Transaction, Budget
from django.contrib.auth.models import User
from django.core.validators import validate_email
from django.core.exceptions import ValidationError




class TransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transaction
        fields = ['id', 'user', 'deposit_amount', 'withdrawal_amount', 'transfer_amount', 'account_balance', 'created_at']
        read_only_fields = ['username', 'account_balance', 'created_at']
    
    def validate(self, data):
        deposit = data.get('deposit_amount', 0) or 0
        withdrawal = data.get('withdrawal_amount', 0) or 0
        transfer = data.get('transfer_amount', 0) or 0

        if deposit < 0 or withdrawal < 0 or transfer < 0:
            raise serializers.ValidationError("Amounts cannot be negative")

        if deposit == 0 and withdrawal == 0 and transfer == 0:
            raise serializers.ValidationError(
                "At least one of deposit, withdrawal, or transfer must be greater than 0"
            )

        # Check balance for withdrawal/transfer
        user = data.get('user')
        if user and (withdrawal > 0 or transfer > 0):
            if user.users.account_balance < (withdrawal + transfer):
                raise serializers.ValidationError("Insufficient balance")
        return data

class UsersSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)
    email = serializers.EmailField(source="user.email", read_only=True)
    transaction_history = serializers.SerializerMethodField()  
    goal_amount = serializers.SerializerMethodField()
    spent_amount = serializers.SerializerMethodField()

    class Meta:
        model = Users
        fields = (
            'id', 'username', 'email', 'account_balance', 
            'personal_info', 'goal_amount', 'spent_amount', 'transaction_history'
        )

    def get_transaction_history(self, obj):
        transactions = obj.transactions.all().order_by('created_at')
        return TransactionSerializer(transactions, many=True).data

    def get_goal_amount(self, obj):
        budget = obj.budget.first()
        return budget.goal_amount if budget else 0.0
    
    def get_spent_amount(self, obj):
        budget = obj.budget.first()
        return budget.spent_amount if budget else 0.0


class RegisterSerializer(serializers.ModelSerializer):
    """ For registering new users with password """
    class Meta:
        model = User
        fields = ('username', 'email', 'password')
        extra_kwargs = {"password": {"write_only": True}}

    def validate_email(self, value):
        # Check email format
        try:
            validate_email(value)
        except ValidationError:
            raise serializers.ValidationError("Enter a valid email address")

        # Check if email already exists
        # if User.objects.filter(email=value).exists():
        #     raise serializers.ValidationError("Email already exists")
        return value

    def validate_username(self, value):
        if " " in value:
            raise serializers.ValidationError("Username cannot contain spaces")
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError("Username already exists")
        return value

    def validate_password(self, value):
        if len(value) < 8:
            raise serializers.ValidationError("Password must be 8 or more characters")
        return value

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

    def validate_goal_amount(self, value):
        """ Ensure goal amount is positive """
        if value <= 0:
            raise serializers.ValidationError("Goal amount must be greater than 0.")
        return value

    def validate_month(self, value):
        """ Ensure month is not empty and properly formatted """
        if not value:
            raise serializers.ValidationError("Month is required.")
        # Example: restrict to YYYY-MM format if your model stores it as CharField
        # Or check uniqueness for user+month if that's your rule
        return value