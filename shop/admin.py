# shop/admin.py
from django.contrib import admin
from .models import Collection, Product, CartItem, Order

@admin.register(Collection)
class CollectionAdmin(admin.ModelAdmin):
    prepopulated_fields = {"slug": ("title",)}

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("title", "collection", "price", "available")
    prepopulated_fields = {"slug": ("title",)}
    list_filter = ("available", "collection")

admin.site.register(CartItem)
admin.site.register(Order)
