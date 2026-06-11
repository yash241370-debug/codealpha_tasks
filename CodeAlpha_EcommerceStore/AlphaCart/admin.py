# AlphaCart/admin.py
from django.contrib import admin
# Apne naye case-sensitive module se saare models import karo
from .models import Product, Order, OrderItem, Review

# Saare models ko admin dashboard par register kar rahe hain
admin.site.register(Product)
admin.site.register(Order)
admin.site.register(OrderItem)
admin.site.register(Review)
