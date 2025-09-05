from django .urls import path
from .views import (
    get_user, user_detail,
    get_transactions, create_transaction, update_transaction,
    export_csv_view, register_user, update_user, convert_balance,
    set_budget,get_budget_status, update_account, delete_user,
    delete_transaction, 
)

urlpatterns = [
    path('register/', register_user, name='register'),
    path('update/account/', update_account, name='update_account'),

    path('', get_user, name='get_user'),
    path('<int:user_id>/delete/', delete_user, name='delete_user'),
    path('<int:user_id>/', user_detail, name='user_detail'),
    path('<int:user_id>/update/', update_user, name='update_user'),

    path('transactions/', get_transactions, name='get_transactions'),
    path('<int:user_id>/transactions/create/', create_transaction, name='create_transaction'),
    path('<int:user_id>/transactions/<int:transaction_id>/',update_transaction , name='transaction_detail'),
    path('<int:user_id>/transactions/<int:transaction_id>/delete/', delete_transaction, name='delete_transaction'),
    # path('<int:user_id>/transactions/<int:transaction_id>/delete/', delete_transaction, name='delete_transaction'),

    path('export/', export_csv_view, name='export_csv'),

    path('balance/convert/', convert_balance, name='convert_balance'),

    path('budget/set/', set_budget, name='set_budget'),
    path('budget/status/', get_budget_status, name='get_budget_status'),

]



