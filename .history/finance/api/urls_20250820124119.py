from django .urls import path
from .views import (
    get_user, user_detail,
    get_transactions, create_transaction, update_transaction,
    export_csv_view, register_user, update_user, convert_balance, set_budget
)



urlpatterns = [
    path('register/', register_user, name='register'),
    path('', get_user, name='get_user'),
    # path('create/', create_user, name='create_user'),
    path('<int:user_id>/', user_detail, name='user_detail'),
    path('<int:user_id>/update/', update_user, name='update_user'),
    path('transactions/', get_transactions, name='get_transactions'),
    path('<int:user_id>/transactions/create/', create_transaction, name='create_transaction'),
    path('<int:user_id>/transactions/<int:transaction_id>/',update_transaction , name='transaction_detail'),

    path('export/', export_csv_view, name='export_csv'),

    path('balance/convert/', convert_balance, name='convert_balance'),

    path('budget/set/', set_budget, name='set_budget'),
]


    # # Calculate spent amount from transactions
    # start_month = month.replace(day=1)
    # end_month = month.replace(day=28)  # Simplified
    # total_spent = Transaction.objects.filter(
    #     username=user_profile,
    #     created_at__range=[start_month, end_month]
    # ).aggregate(
    #     total=Sum('deposit_amount') + Sum('withdrawal_amount') + Sum('transfer_amount')
    # )['total'] or 0

    # budget.spent_amount = total_spent
    # budget.save()

    # return Response(BudgetSerializer(budget).data)
