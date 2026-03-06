from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone

from .models import Gate, GatePass, Approval, GateEvent
from .serializers import GatePassSerializer
from .utils import generate_signature
from django.shortcuts import get_object_or_404, render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login
from django.utils import timezone
from django.http import HttpResponse
import csv
from django.contrib import messages
from .utils import role_required
from accounts.forms import RegisterForm




class CreateGatePass(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        data = request.data
        payload = {
            "user": request.user.id,
            "type": data["pass_type"],
            "valid_to": data["valid_to"]
        }
        payload["sig"] = generate_signature(payload)

        gatepass = GatePass.objects.create(
            pass_number=f"GP-{timezone.now().timestamp()}",
            pass_type=data["pass_type"],
            requester=request.user,
            purpose=data["purpose"],
            valid_from=data["valid_from"],
            valid_to=data["valid_to"],
            qr_data=payload
        )

        return Response(GatePassSerializer(gatepass).data)


class ApproveGatePass(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        gatepass = GatePass.objects.get(id=pk)
        gatepass.status = "APPROVED"
        gatepass.save()

        Approval.objects.create(
            gatepass=gatepass,
            approver=request.user,
            status="APPROVED",
            remarks=request.data.get("remarks", "")
        )

        return Response({"message": "Approved"})


class ScanGatePass(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        pass_number = request.data.get("pass_number")
        gatepass = GatePass.objects.get(pass_number=pass_number)

        if gatepass.status != "APPROVED":
            return Response({"error": "Invalid pass"}, status=400)

        gatepass.status = "ACTIVE"
        gatepass.save()

        GateEvent.objects.create(
            gatepass=gatepass,
            scanned_by=request.user,
            check_in=timezone.now()
        )

        return Response({"message": "Entry allowed"})


class CheckOut(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        pass_number = request.data.get("pass_number")
        event = GateEvent.objects.filter(
            gatepass__pass_number=pass_number,
            check_out__isnull=True
        ).last()

        event.check_out = timezone.now()
        event.save()

        event.gatepass.status = "CHECKED_OUT"
        event.gatepass.save()

        return Response({"message": "Checked out"})
    
# ---------------- UI AUTH ----------------

# 1. LOGIN VIEW (Public)
def login_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    if request.method == "POST":
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect("dashboard")
        messages.error(request, "Invalid username or password")
    return render(request, "core/login.html")

# 2. REGISTER VIEW (Public)
def register_view(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome {user.username}! Your account is created.")
            return redirect("dashboard")
    else:
        form = RegisterForm()
    return render(request, "core/register.html", {"form": form})

# 3. DASHBOARD (Role-Based Filtering)
@login_required
def dashboard(request):
    # 1. First, mark old passes as expired
    from django.utils import timezone
    GatePass.objects.filter(
        status__in=['APPROVED', 'ACTIVE'], 
        valid_to__lt=timezone.now()
    ).update(status='EXPIRED')

    # 2. Get Statistics for Admin Cards
    stats = {
        'total_inside': GatePass.objects.filter(status='ACTIVE').count(),
        'pending_approvals': GatePass.objects.filter(status='PENDING').count(),
        'today_entries': GateEvent.objects.filter(check_in__date=timezone.now().date()).count()
    }

    # 3. Initialize gatepasses variable so it always exists
    gatepasses = GatePass.objects.none()

    # 4. Filter based on Role
    user_role = getattr(request.user, 'role', 'REQUESTER')

    if user_role == 'ADMIN':
        gatepasses = GatePass.objects.all().order_by('-id')
    elif user_role == 'APPROVER':
        gatepasses = GatePass.objects.filter(status="PENDING").order_by('-id')
    elif user_role == 'SECURITY':
        gatepasses = GatePass.objects.filter(status__in=["APPROVED", "ACTIVE", "EXPIRED"]).order_by('-id')
    else:
        # Catch-all for Requesters or undefined roles
        gatepasses = GatePass.objects.filter(requester=request.user).order_by('-id')

    # 5. THE RETURN STATEMENT (Must be at the very edge of the function)
    return render(request, "core/dashboard.html", {
        "gatepasses": gatepasses,
        "stats": stats
    })

# 4. CREATE GATEPASS (Requester & Admin Only)
@login_required
@role_required(allowed_roles=['REQUESTER', 'ADMIN'])
def create_gatepass_ui(request):
    # 1. Fetch all gates for the dropdown
    gates = Gate.objects.all()

    if request.method == "POST":
        # 2. Get the gate ID from the form
        gate_id = request.POST.get("gate_id")
        
        GatePass.objects.create(
            pass_type=request.POST["pass_type"],
            requester=request.user,
            purpose=request.POST["purpose"],
            person_name=request.POST.get("person_name", ""),
            vehicle_no=request.POST.get("vehicle_no", ""),
            material_details=request.POST.get("material_details", ""),
            is_returnable="is_returnable" in request.POST,
            valid_from=request.POST["valid_from"],
            valid_to=request.POST["valid_to"],
            entry_gate_id=gate_id, # 3. Save the gate
            id_type=request.POST.get("id_type"),
            id_document=request.FILES.get("id_document"),
        )
        messages.success(request, "Request submitted. Approver will verify your ID proof.")
        return redirect("dashboard")

    # 4. Pass 'gates' to the HTML template
    return render(request, "core/create_gatepass.html", {"gates": gates})

# 5. APPROVE LIST (Approver & Admin Only)
@login_required
@role_required(allowed_roles=['APPROVER', 'ADMIN'])
def approve_list(request):
    gatepasses = GatePass.objects.filter(status="PENDING")
    return render(request, "core/approve_list.html", {"gatepasses": gatepasses})

# 6. APPROVE ACTION (Approver & Admin Only)
@login_required
@role_required(allowed_roles=['APPROVER', 'ADMIN'])
def approve_ui(request, pk):
    gatepass = get_object_or_404(GatePass, id=pk)
    gatepass.status = "APPROVED"
    gatepass.save()
    
    # Audit trail
    Approval.objects.create(gatepass=gatepass, approver=request.user, status="APPROVED")
    
    messages.success(request, f"Pass {gatepass.pass_number} Approved")
    return redirect("approve_list")

# 7. SCAN / CHECK-IN (Security & Admin Only)
@login_required
@role_required(allowed_roles=['SECURITY', 'ADMIN'])
def scan_ui(request):
    gates = Gate.objects.all()

    if request.method == "POST":
        pass_num = request.POST.get("pass_number")
        action = request.POST.get("action")
        gate_id = request.POST.get("gate_id") 
        
        try:
            gp = GatePass.objects.get(pass_number=pass_num)
            selected_gate = Gate.objects.get(id=gate_id) if gate_id else None
            now = timezone.now()

            # --- STRICT GATE VALIDATION ---
            # If the pass has a specific entry gate assigned, check if it matches
            if gp.entry_gate and selected_gate and gp.entry_gate != selected_gate:
                messages.error(request, f"❌ WRONG GATE: This pass is authorized for '{gp.entry_gate.name}' only. You are currently at '{selected_gate.name}'.")
                return render(request, "core/scan.html", {"gates": gates})

            # --- CASE A: DENY ENTRY ---
            if action == "deny":
                gp.status = "REJECTED"
                gp.deny_reason = request.POST.get("reason", "No reason provided")
                gp.save()
                messages.error(request, f"🚫 Entry Denied for {gp.person_name}.")

            # --- CASE B: VERIFY (Check-In or Check-Out) ---
            else:
                if gp.valid_to < now:
                    gp.status = 'EXPIRED'
                    gp.save()
                    messages.error(request, "❌ ACCESS DENIED: Pass Expired.")

                elif gp.status in ["APPROVED", "CHECKED_OUT"]:
                    gp.status = "ACTIVE"
                    gp.save()
                    # Link the event to the ACTUAL gate used
                    GateEvent.objects.create(
                        gatepass=gp, scanned_by=request.user, 
                        gate=selected_gate, check_in=now
                    )
                    messages.success(request, f"✅ ENTRY ALLOWED at {selected_gate.name}")

                elif gp.status == "ACTIVE":
                    event = GateEvent.objects.filter(gatepass=gp, check_out__isnull=True).last()
                    if event:
                        event.check_out = now
                        event.save()
                    gp.status = "APPROVED"
                    gp.save()
                    messages.warning(request, f"🏁 EXIT RECORDED at {selected_gate.name}")

        except GatePass.DoesNotExist:
            messages.error(request, "❓ INVALID PASS.")
        except Gate.DoesNotExist:
            messages.error(request, "⚠️ Please select your current Gate location.")

    return render(request, "core/scan.html", {"gates": gates})

# 8. CHECKOUT (Security & Admin Only)
@login_required
@role_required(allowed_roles=['SECURITY', 'ADMIN'])
def checkout_ui(request):
    if request.method == "POST":
        pass_num = request.POST["pass_number"]
        event = GateEvent.objects.filter(gatepass__pass_number=pass_num, check_out__isnull=True).last()

        if event:
            event.check_out = timezone.now()
            event.save()
            event.gatepass.status = "CHECKED_OUT"
            event.gatepass.save()
            messages.success(request, f"CHECKED OUT: {event.gatepass.person_name} has left.")
        else:
            messages.error(request, "Error: This pass was not checked in or is already checked out.")

    return render(request, "core/checkout.html")

@login_required
def pass_detail_ui(request, pk):
    gatepass = get_object_or_404(GatePass, id=pk)
    
    # Permission Check: Requestor can only see their own
    if request.user.role == 'REQUESTER' and gatepass.requester != request.user:
        messages.error(request, "Access Denied.")
        return redirect('dashboard')
        
    return render(request, "core/pass_detail.html", {"g": gatepass})

@login_required
@role_required(allowed_roles=['ADMIN'])
def export_movement_report(request):
    # Security: only Admin can export
    if request.user.role != 'ADMIN':
        return HttpResponse("Unauthorized", status=401)
        
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="Movement_Log_{timezone.now().date()}.csv"'

    writer = csv.writer(response)
    # Header row
    writer.writerow(['Pass ID', 'Person Name', 'Type', 'Gate used', 'Officer', 'Entry Time', 'Exit Time'])

    # Get all check-in/out events from the GateEvent model
    events = GateEvent.objects.all().order_by('-check_in')
    
    for e in events:
        writer.writerow([
            e.gatepass.pass_number,
            e.gatepass.person_name,
            e.gatepass.pass_type,
            e.gate.name if e.gate else "N/A",
            e.scanned_by.username,
            e.check_in.strftime("%Y-%m-%d %H:%M"),
            e.check_out.strftime("%Y-%m-%d %H:%M") if e.check_out else "Still Inside"
        ])

    return response