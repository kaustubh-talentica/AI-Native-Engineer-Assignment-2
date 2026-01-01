from rest_framework import serializers
from .models import Product, Order, ReturnRequest

class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ['id', 'name']

class OrderSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    product_id = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.all(), source='product', write_only=True
    )
    class Meta:
        model = Order
        fields = ['id', 'product', 'product_id', 'quantity', 'state', 'created_at', 'updated_at']
        read_only_fields = ['id', 'state', 'created_at', 'updated_at']

class ReturnRequestSerializer(serializers.ModelSerializer):
    order = OrderSerializer(read_only=True)
    order_id = serializers.PrimaryKeyRelatedField(
        queryset=Order.objects.all(), source='order', write_only=True
    )
    class Meta:
        model = ReturnRequest
        fields = ['id', 'order', 'order_id', 'state', 'created_at', 'updated_at']
        read_only_fields = ['id', 'state', 'created_at', 'updated_at']


