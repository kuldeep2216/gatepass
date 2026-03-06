from rest_framework.permissions import BasePermission, SAFE_METHODS

class IsAdminUser(BasePermission):
    """Full access to everything (Override, Reports, etc.)"""
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == "ADMIN"

class CanCreateRequest(BasePermission):
    """REQ and ADMIN can create requests"""
    def has_permission(self, request, view):
        if not request.user.is_authenticated: return False
        return request.user.role in ["REQUESTER", "ADMIN"]

class CanUpdateCancel(BasePermission):
    """
    REQ can update/cancel ONLY IF pass is PENDING.
    ADMIN can update/cancel anytime.
    """
    def has_object_permission(self, request, view, obj):
        if request.user.role == "ADMIN":
            return True
        if request.user.role == "REQUESTER":
            # Requester can only edit if pass is not yet approved/rejected
            return obj.requester == request.user and obj.status == "PENDING"
        return False

class CanApproveReject(BasePermission):
    """APP and ADMIN can Approve/Reject"""
    def has_permission(self, request, view):
        if not request.user.is_authenticated: return False
        return request.user.role in ["APPROVER", "ADMIN"]

class CanCheckInOut(BasePermission):
    """SEC and ADMIN can Check-in/out"""
    def has_permission(self, request, view):
        if not request.user.is_authenticated: return False
        return request.user.role in ["SECURITY", "ADMIN"]

class CanViewReports(BasePermission):
    """ONLY ADMIN can see reports"""
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == "ADMIN"