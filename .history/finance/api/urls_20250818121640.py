from django .urls import path
from .views import get_user, create_user, user_detail, get_transactions, create_transaction, transaction_detail

urlpatterns = [
    path('', get_user, name='get_user'),
    path('create/', create_user, name='create_user'),
    path('<int:user_id>/', user_detail, name='user_detail'),
    path('transactions/', get_transactions, name='get_transactions'),
    path('<int:user_id>/transactions/create/', create_transaction, name='create_transaction'),
    path('<int:user_id>/transactions/<int:transaction_id>/', transaction_detail, name='transaction_detail'),
]


# @api_view(['POST'])
# def borrow_book(request):
#     try:
#         book = Book.objects.get(pk=request.data['book'])
#         user = User.objects.get(pk=request.data['user'])
#     except (Book.DoesNotExist, User.DoesNotExist):
#         return Response(status=status.HTTP_404_NOT_FOUND)
#     serializer = BorrowSerializer(data=request.data)

#     if serializer.is_valid():
#         if book.quantity > 0:
#             book.quantity -= 1
#             book.save()
#             serializer.save()
#             return Response(serializer.data, status=status.HTTP_201_CREATED)
#         else:
#             return Response({"error": "Book not available"}, status=status.HTTP_400_BAD_REQUEST)
#     return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)