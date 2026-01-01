from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.exceptions import ValidationError
from .models import Order, ReturnRequest, Product
from .serializers import OrderSerializer, ReturnRequestSerializer
from .tasks import generate_invoice_pdf, process_refund, simulate_send_invoice_email

class OrderCreateView(generics.CreateAPIView):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer
class OrderPayView(APIView):
    def post(self, request, pk):
        try:
            order = Order.objects.get(pk=pk)
            order.transition(Order.State.PAID)
            serializer = OrderSerializer(order)
            return Response(serializer.data)
        except Order.DoesNotExist:
            return Response({'detail': 'Order not found.'}, status=status.HTTP_404_NOT_FOUND)
        except ValueError as e:
            raise ValidationError({'detail': str(e)})

class OrderCancelView(APIView):
    def post(self, request, pk):
        try:
            order = Order.objects.get(pk=pk)
            order.transition(Order.State.CANCELLED)
            serializer = OrderSerializer(order)
            return Response(serializer.data)
        except Order.DoesNotExist:
            return Response({'detail': 'Order not found.'}, status=status.HTTP_404_NOT_FOUND)
        except ValueError as e:
            raise ValidationError({'detail': str(e)})

class OrderAdvanceStateView(APIView):
    def post(self, request, pk):
        next_state = request.data.get('next_state')
        try:
            order = Order.objects.get(pk=pk)
            prev_state = order.state
            order.transition(next_state)
            serializer = OrderSerializer(order)

            # If transitioned to SHIPPED, trigger PDF generation task and simulate email sending
            if prev_state != Order.State.SHIPPED and order.state == Order.State.SHIPPED:
                generate_invoice_pdf.delay(order.id)
                simulate_send_invoice_email.delay(order.id, "customer@example.com")  # Simulated email
            return Response(serializer.data)
        except Order.DoesNotExist:
            return Response({'detail': 'Order not found.'}, status=status.HTTP_404_NOT_FOUND)
        except ValueError as e:
            raise ValidationError({'detail': str(e)})

class ReturnRequestCreateView(generics.CreateAPIView):
    queryset = ReturnRequest.objects.all()
    serializer_class = ReturnRequestSerializer
class ReturnRequestAdvanceView(APIView):
    def post(self, request, pk):
        next_state = request.data.get('next_state')
        try:
            rr = ReturnRequest.objects.get(pk=pk)
            prev_state = rr.state
            rr.transition(next_state)
            serializer = ReturnRequestSerializer(rr)

            # If transitioned to COMPLETED, trigger simulated refund processing
            if prev_state != rr.State.COMPLETED and rr.state == rr.State.COMPLETED:
                process_refund.delay(rr.order.id)

            return Response(serializer.data)
        except ReturnRequest.DoesNotExist:
            return Response({'detail': 'Return request not found.'}, status=status.HTTP_404_NOT_FOUND)
        except ValueError as e:
            raise ValidationError({'detail': str(e)})
