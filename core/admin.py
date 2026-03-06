from django.contrib import admin
from .models import Gate, GatePass, GateEvent, Approval

# 1. Register the Gate Model (To add Main Gate, Back Gate, etc.)
@admin.register(Gate)
class GateAdmin(admin.ModelAdmin):
    list_display = ('name', 'location_desc')
    search_fields = ('name',)

# 2. Register GatePass (To view all requests)
@admin.register(GatePass)
class GatePassAdmin(admin.ModelAdmin):
    list_display = ('pass_number', 'person_name', 'pass_type', 'status')
    list_filter = ('status', 'pass_type', )
    search_fields = ('pass_number', 'person_name', 'vehicle_no')
    readonly_fields = ('pass_number', 'qr_code', )

# 3. Register GateEvent (To see the Audit Log of entries/exits)
@admin.register(GateEvent)
class GateEventAdmin(admin.ModelAdmin):
    list_display = ('gatepass', 'gate', 'scanned_by', 'check_in', 'check_out')
    list_filter = ('gate', 'check_in')

# 4. Register Approval (To see manager remarks)
@admin.register(Approval)
class ApprovalAdmin(admin.ModelAdmin):
    list_display = ('gatepass', 'approver', 'status', 'approved_at')