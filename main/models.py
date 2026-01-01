from django.db import models

class Product(models.Model):
    name = models.CharField(max_length=255, unique=True)
    def __str__(self):
        return self.name

class Order(models.Model):
    class State(models.TextChoices):
        CREATED = 'created', 'Created'
        PAID = 'paid', 'Paid'
        SHIPPED = 'shipped', 'Shipped'
        DELIVERED = 'delivered', 'Delivered'
        CANCELLED = 'cancelled', 'Cancelled'
        RETURN_REQUESTED = 'return_requested', 'Return Requested'
        RETURNED = 'returned', 'Returned'

    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    state = models.CharField(
        max_length=24,
        choices=State.choices,
        default=State.CREATED,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def can_transition(self, new_state:str) -> bool:
        allowed = {
            self.State.CREATED: [self.State.PAID, self.State.CANCELLED],
            self.State.PAID: [self.State.SHIPPED, self.State.CANCELLED],
            self.State.SHIPPED: [self.State.DELIVERED],
            self.State.DELIVERED: [self.State.RETURN_REQUESTED],
            self.State.RETURN_REQUESTED: [self.State.RETURNED],
            self.State.RETURNED: [],
            self.State.CANCELLED: [],
        }
        return new_state in allowed[self.state]

    def transition(self, new_state:str):
        if not self.can_transition(new_state):
            raise ValueError(f'Invalid transition from {self.state} to {new_state}')
        prev = self.state
        self.state = new_state
        self.save()
        StateChangeLog.objects.create(
            content_type='order',
            object_id=self.pk,
            from_state=prev,
            to_state=new_state
        )

class ReturnRequest(models.Model):
    class State(models.TextChoices):
        INITIATED = 'initiated', 'Initiated'
        APPROVED = 'approved', 'Approved'
        REJECTED = 'rejected', 'Rejected'
        PICKED_UP = 'picked_up', 'Picked Up'
        RECEIVED = 'received', 'Received'
        COMPLETED = 'completed', 'Completed'

    order = models.ForeignKey(Order, on_delete=models.CASCADE)
    state = models.CharField(
        max_length=24,
        choices=State.choices,
        default=State.INITIATED,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def can_transition(self, new_state:str) -> bool:
        allowed = {
            self.State.INITIATED: [self.State.APPROVED, self.State.REJECTED],
            self.State.APPROVED: [self.State.PICKED_UP, self.State.REJECTED],
            self.State.PICKED_UP: [self.State.RECEIVED],
            self.State.RECEIVED: [self.State.COMPLETED],
            self.State.COMPLETED: [],
            self.State.REJECTED: [],
        }
        return new_state in allowed[self.state]

    def transition(self, new_state:str):
        if not self.can_transition(new_state):
            raise ValueError(f'Invalid transition from {self.state} to {new_state}')
        prev = self.state
        self.state = new_state
        self.save()
        StateChangeLog.objects.create(
            content_type='return_request',
            object_id=self.pk,
            from_state=prev,
            to_state=new_state
        )

class StateChangeLog(models.Model):
    content_type = models.CharField(max_length=32)  # e.g. 'order' or 'return_request'
    object_id = models.PositiveIntegerField()
    from_state = models.CharField(max_length=24)
    to_state = models.CharField(max_length=24)
    changed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"[{self.changed_at}] {self.content_type} {self.object_id}: {self.from_state}→{self.to_state}"
