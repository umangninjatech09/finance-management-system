from django .urls import path
from .views import (
    get_user, create_user, user_detail,
    get_transactions, create_transaction, update_transaction,
    export_csv_view, register_user
)
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView



urlpatterns = [
    path('', get_user, name='get_user'),
    path('create/', create_user, name='create_user'),
    path('<int:user_id>/', user_detail, name='user_detail'),

    path('transactions/', get_transactions, name='get_transactions'),
    path('<int:user_id>/transactions/create/', create_transaction, name='create_transaction'),
    path('<int:user_id>/transactions/<int:transaction_id>/',update_transaction , name='transaction_detail'),
    path('register/', register_user, name='register_user'),

    path('export/', export_csv_view, name='export_csv'),

    path('token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]



