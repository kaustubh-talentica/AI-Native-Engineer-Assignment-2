from django.contrib import admin

from .models import Product, Order, ReturnRequest, StateChangeLog

admin.site.register(Product)
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'product', 'quantity', 'state', 'created_at', 'updated_at')

@admin.register(ReturnRequest)
class ReturnRequestAdmin(admin.ModelAdmin):
    list_display = ('id', 'order', 'state', 'created_at', 'updated_at')
    actions = ['approve_return', 'reject_return']

    def approve_return(self, request, queryset):
        if not request.user.is_superuser and not request.user.is_staff:
            from django.contrib import messages
            self.message_user(request, "You do not have permission to approve returns.", level=messages.ERROR)
            return
        for obj in queryset:
            if obj.can_transition(obj.State.APPROVED):
                obj.transition(obj.State.APPROVED)
    approve_return.short_description = "Approve selected return requests"

    def reject_return(self, request, queryset):
        if not request.user.is_superuser and not request.user.is_staff:
            from django.contrib import messages
            self.message_user(request, "You do not have permission to reject returns.", level=messages.ERROR)
            return
        for obj in queryset:
            if obj.can_transition(obj.State.REJECTED):
                obj.transition(obj.State.REJECTED)
    reject_return.short_description = "Reject selected return requests"

@admin.register(StateChangeLog)
class StateChangeLogAdmin(admin.ModelAdmin):
    list_display = ('id', 'content_type', 'object_id', 'from_state', 'to_state', 'changed_at')
