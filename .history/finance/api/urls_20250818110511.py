from django .urls import path
from .views import get_user, create_user, user_detail

urlpatterns = [
    path('', get_user, name='get_user'),
    path('create/', create_user, name='create_user'),
    path('users/<int:user_id>/detail/', user_detail, name='user_detail'),    
   
]