from celery import shared_task
import time

@shared_task
def generate_invoice_pdf(order_id):
    """
    Simulate PDF invoice generation for an order. Replace this
    logic with actual PDF generation as needed.
    """
    time.sleep(2)  # Simulate long-running task
    # Normally: fetch order details and generate a PDF file.
    # Here: just return a success message
    return f"Invoice PDF generated for order {order_id}."

@shared_task
def process_refund(order_id):
    """
    Simulate processing a refund for a completed return.
    In a real scenario, this would call a payment API (here, dummy response only).
    """
    time.sleep(2)  # Simulate payment API call
    # Simulated dummy refund:
    return {"success": True, "order_id": order_id, "message": f"Refund processed for order {order_id}."}

@shared_task
def simulate_send_invoice_email(order_id, email):
    """
    Simulated invoice email sending. No real email backend, just log or pretend to send.
    """
    time.sleep(1)  # Simulate network/email send delay
    print(f"Simulated: Invoice email sent for order {order_id} to {email}.")
    return True
