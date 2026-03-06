import json
import hmac
import hashlib
from django.conf import settings
from django.contrib import messages
from django.shortcuts import redirect

def generate_signature(payload):
    msg = json.dumps(payload, sort_keys=True)
    return hmac.new(
        settings.SECRET_KEY.encode(),
        msg.encode(),
        hashlib.sha256
    ).hexdigest()
from django.core.exceptions import PermissionDenied

def role_required(allowed_roles=[]):
    def decorator(view_func):
        def _wrapped_view(request, *args, **kwargs):
            # 1. Check if the user has the required role OR is an ADMIN
            if request.user.role in allowed_roles or request.user.role == 'ADMIN':
                return view_func(request, *args, **kwargs)
            
            # 2. FIX: If they don't have the role, send them to dashboard with an error
            messages.error(request, f"Access Denied: You do not have permission to access this page.")
            return redirect('dashboard') 
            
        return _wrapped_view
    return decorator