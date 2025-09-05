from django .urls import path
from .views import ( 
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView



urlpatterns = [
    path('', get_user, name='get_user'),
    path('create/', create_user, name='create_user'),
    path('<int:user_id>/', user_detail, name='user_detail'),

    path('transactions/', get_transactions, name='get_transactions'),
    path('<int:user_id>/transactions/create/', create_transaction, name='create_transaction'),
    path('<int:user_id>/transactions/<int:transaction_id>/',update_transaction , name='transaction_detail'),
    
    path('export/', export_csv_view, name='export_csv'),

    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]



