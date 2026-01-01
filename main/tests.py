from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from .models import Product, Order, ReturnRequest, StateChangeLog
from unittest.mock import patch

class OrderModelTests(TestCase):
    def setUp(self):
        self.product = Product.objects.create(name='Widget')
        self.order = Order.objects.create(product=self.product, quantity=2)

    def test_valid_state_transitions(self):
        transitions = [Order.State.PAID, Order.State.SHIPPED, Order.State.DELIVERED]
        for state in transitions:
            self.order.transition(state)
            self.assertEqual(self.order.state, state)

    def test_invalid_transition_raises(self):
        with self.assertRaises(ValueError):
            self.order.transition(Order.State.SHIPPED)

    def test_state_change_log_created(self):
        prev_count = StateChangeLog.objects.count()
        self.order.transition(Order.State.PAID)
        self.assertEqual(StateChangeLog.objects.count(), prev_count + 1)
        log = StateChangeLog.objects.latest('changed_at')
        self.assertEqual(log.from_state, Order.State.CREATED)
        self.assertEqual(log.to_state, Order.State.PAID)

class ReturnRequestModelTests(TestCase):
    def setUp(self):
        self.product = Product.objects.create(name='Gadget')
        self.order = Order.objects.create(product=self.product, quantity=1, state=Order.State.DELIVERED)
        self.rr = ReturnRequest.objects.create(order=self.order)

    def test_valid_states(self):
        self.rr.transition(ReturnRequest.State.APPROVED)
        self.rr.transition(ReturnRequest.State.PICKED_UP)
        self.rr.transition(ReturnRequest.State.RECEIVED)
        self.rr.transition(ReturnRequest.State.COMPLETED)
        self.assertEqual(self.rr.state, ReturnRequest.State.COMPLETED)

    def test_invalid_reject_from_initiated(self):
        self.rr.transition(ReturnRequest.State.REJECTED)
        self.assertEqual(self.rr.state, ReturnRequest.State.REJECTED)

    def test_invalid_transition_raises(self):
        self.rr.transition(ReturnRequest.State.APPROVED)
        with self.assertRaises(ValueError):
            self.rr.transition(ReturnRequest.State.RECEIVED)

    def test_state_change_log_created(self):
        prev_count = StateChangeLog.objects.count()
        self.rr.transition(ReturnRequest.State.REJECTED)
        self.assertEqual(StateChangeLog.objects.count(), prev_count + 1)

class OrderApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        from django.contrib.auth import get_user_model
        self.user = get_user_model().objects.create_user('testuser', 'test@example.com', 'pw')
        self.client.force_authenticate(self.user)
        self.product = Product.objects.create(name='WidgetApi')
        self.order = Order.objects.create(product=self.product, quantity=2)

    def test_order_pay_transition(self):
        url = reverse('order-pay', args=[self.order.id])
        resp = self.client.post(url)
        self.assertEqual(resp.status_code, 200)
        self.order.refresh_from_db()
        self.assertEqual(self.order.state, Order.State.PAID)

    def test_order_invalid_pay(self):
        self.order.state = Order.State.PAID
        self.order.save()
        url = reverse('order-pay', args=[self.order.id])
        resp = self.client.post(url)
        self.assertEqual(resp.status_code, 400)

    @patch('main.tasks.generate_invoice_pdf.delay')
    @patch('main.tasks.simulate_send_invoice_email.delay')
    def test_ship_order_triggers_tasks(self, mock_email, mock_pdf):
        self.order.state = Order.State.PAID
        self.order.save()
        url = reverse('order-advance', args=[self.order.id])
        resp = self.client.post(url, {'next_state': Order.State.SHIPPED}, format='json')
        self.assertEqual(resp.status_code, 200)
        self.order.refresh_from_db()
        self.assertEqual(self.order.state, Order.State.SHIPPED)
        mock_pdf.assert_called_once_with(self.order.id)
        mock_email.assert_called_once()

class ReturnApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        from django.contrib.auth import get_user_model
        self.user = get_user_model().objects.create_user('testuser2', 'test2@example.com', 'pw')
        self.client.force_authenticate(self.user)
        self.product = Product.objects.create(name='GadgetApi')
        self.order = Order.objects.create(product=self.product, quantity=1, state=Order.State.DELIVERED)
        self.rr = ReturnRequest.objects.create(order=self.order)

    @patch('main.tasks.process_refund.delay')
    def test_return_complete_triggers_refund(self, mock_refund):
        self.rr.state = ReturnRequest.State.RECEIVED
        self.rr.save()
        url = reverse('return-advance', args=[self.rr.id])
        resp = self.client.post(url, {'next_state': ReturnRequest.State.COMPLETED}, format='json')
        self.assertEqual(resp.status_code, 200)
        self.rr.refresh_from_db()
        self.assertEqual(self.rr.state, ReturnRequest.State.COMPLETED)
        mock_refund.assert_called_once_with(self.order.id)
