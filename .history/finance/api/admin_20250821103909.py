from django.contrib import admin
from .models import Users, Transaction, Budget

# Simple registration
admin.site.register(Users)
admin.site.register(Transaction)
admin.site.register(Budget)



@admin.register(Users)
class UsersAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'account_balance')
    search_fields = ('user__username', 'user__email')


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'deposit_amount', 'withdrawal_amount',
                    'transfer_amount', 'account_balance', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('user__user__username',)


@admin.register(Budget)
class BudgetAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'month', 'goal_amount', 'spent_amount')
    list_filter = ('month',)
    search_fields = ('user__user__username',)
