from django.contrib import admin
from .models import Users, Transaction, Budget

# Simple registration
admin.site.register(Users)
admin.site.register(Transaction)
admin.site.register(Budget)



