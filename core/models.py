import qrcode
from io import BytesIO
from django.core.files import File
from django.db import models
from django.conf import settings

User = settings.AUTH_USER_MODEL

class Gate(models.Model):
    name = models.CharField(max_length=50) # Main Gate, Back Gate, etc.
    location_desc = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return self.name

class GatePass(models.Model):
    PASS_TYPE = (
        ("EMPLOYEE", "Employee"),
        ("VISITOR", "Visitor"),
        ("MATERIAL", "Material"),
        ("VEHICLE", "Vehicle"),
    )
    STATUS = (
        ("PENDING", "Pending"),
        ("APPROVED", "Approved"),
        ("REJECTED", "Rejected"),
        ("ACTIVE", "Active"),
        ("CHECKED_OUT", "Checked Out"),
    )

    pass_number = models.CharField(max_length=50, unique=True, blank=True)
    pass_type = models.CharField(max_length=20, choices=PASS_TYPE)
    requester = models.ForeignKey(User, on_delete=models.CASCADE, related_name="my_passes")
    purpose = models.TextField()
    ID_TYPE_CHOICES = (
        ('AADHAR', 'Aadhar Card'),
        ('PAN', 'PAN Card'),
        ('LICENSE', 'Driving License'),
        ('PASSPORT', 'Passport'),
        ('VOTER_ID', 'Voter ID'),
    )
    id_type = models.CharField(max_length=20, choices=ID_TYPE_CHOICES, blank=True, null=True)
    id_document = models.FileField(upload_to='id_proofs/', blank=True, null=True) # Supports PDF & Image
    
    # Timing
    valid_from = models.DateTimeField()
    valid_to = models.DateTimeField()
    status = models.CharField(max_length=20, choices=STATUS, default="PENDING")
    
    # Details
    person_name = models.CharField(max_length=100, blank=True)
    vehicle_no = models.CharField(max_length=20, blank=True)
    material_details = models.TextField(blank=True)
    is_returnable = models.BooleanField(default=False)
    entry_gate = models.ForeignKey(Gate, on_delete=models.SET_NULL, null=True, blank=True)
    
    qr_code = models.ImageField(upload_to='qr_codes/', blank=True)
    qr_data = models.JSONField(null=True, blank=True) # To store raw payload if needed

        # Feature 5: Multi-Level Approval Fields
    is_level1_approved = models.BooleanField(default=False)
    is_level2_approved = models.BooleanField(default=False)
    level1_approver = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name="l1_approvals")
    level2_approver = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name="l2_approvals")

    # Feature 3: Identity Verification & Attachments
    id_proof = models.ImageField(upload_to='id_proofs/', blank=True, null=True)
    visitor_photo = models.ImageField(upload_to='visitor_photos/', blank=True, null=True)
    
    # Feature 3: Denial Logic
    deny_reason = models.TextField(blank=True, null=True)

    def save(self, *args, **kwargs):
    # 1. Generate pass number if it doesn't exist
        if not self.pass_number:
            import time
            self.pass_number = f"GP-{int(time.time())}"
        
        # 2. ONLY generate QR code if it hasn't been generated yet
        if not self.qr_code:
            qr = qrcode.QRCode(version=1, box_size=10, border=5)
            qr.add_data(self.pass_number)
            qr.make(fit=True)
            img = qr.make_image(fill='black', back_color='white')
            
            canvas = BytesIO()
            img.save(canvas, format='PNG')
            # save=False avoids an infinite loop during the save process
            self.qr_code.save(f'{self.pass_number}.png', File(canvas), save=False)
        
        super().save(*args, **kwargs)

    def __str__(self):
        return self.pass_number

class Approval(models.Model):
    gatepass = models.ForeignKey(GatePass, on_delete=models.CASCADE, related_name="approvals")
    approver = models.ForeignKey(User, on_delete=models.CASCADE)
    status = models.CharField(max_length=20)
    remarks = models.TextField(blank=True)
    approved_at = models.DateTimeField(auto_now_add=True)

class GateEvent(models.Model):
    gatepass = models.ForeignKey(GatePass, on_delete=models.CASCADE)
    gate = models.ForeignKey(Gate, on_delete=models.SET_NULL, null=True)
    scanned_by = models.ForeignKey(User, on_delete=models.CASCADE)
    check_in = models.DateTimeField(auto_now_add=True)
    check_out = models.DateTimeField(null=True, blank=True)
    logs = models.TextField(blank=True)