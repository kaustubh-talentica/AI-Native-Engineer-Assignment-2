from django.urls import path
from . import views

urlpatterns = [
    path('orders/', views.OrderCreateView.as_view(), name='order-create'),
    path('orders/<int:pk>/pay/', views.OrderPayView.as_view(), name='order-pay'),
    path('orders/<int:pk>/cancel/', views.OrderCancelView.as_view(), name='order-cancel'),
    path('orders/<int:pk>/advance/', views.OrderAdvanceStateView.as_view(), name='order-advance'),
    path('returns/', views.ReturnRequestCreateView.as_view(), name='return-create'),
    path('returns/<int:pk>/advance/', views.ReturnRequestAdvanceView.as_view(), name='return-advance'),
]


