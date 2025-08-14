from fastapi import HTTPException, Depends, Header
from typing import List, Optional
import jwt
import hashlib
from datetime import datetime, timedelta, timezone

# Default admin roles and permissions
DEFAULT_ROLES = {
    "super_admin": {
        "name": "super_admin",
        "display_name": "Super Administrator",
        "permissions": [
            "admin.create", "admin.read", "admin.update", "admin.delete",
            "product.create", "product.read", "product.update", "product.delete",
            "order.create", "order.read", "order.update", "order.delete",
            "customer.create", "customer.read", "customer.update", "customer.delete",
            "analytics.read", "settings.update", "role.manage", "content.manage",
            "payment.manage", "shipping.manage", "tax.manage", "email.manage",
            "review.moderate", "support.manage", "audit.read"
        ]
    },
    "admin": {
        "name": "admin",
        "display_name": "Administrator",
        "permissions": [
            "product.create", "product.read", "product.update", "product.delete",
            "order.read", "order.update", "customer.read", "customer.update",
            "analytics.read", "review.moderate", "support.manage"
        ]
    },
    "manager": {
        "name": "manager",
        "display_name": "Manager",
        "permissions": [
            "product.read", "product.update", "order.read", "order.update",
            "customer.read", "analytics.read", "support.manage"
        ]
    },
    "editor": {
        "name": "editor", 
        "display_name": "Content Editor",
        "permissions": [
            "product.read", "product.update", "content.manage", "review.moderate"
        ]
    },
    "viewer": {
        "name": "viewer",
        "display_name": "Viewer",
        "permissions": [
            "product.read", "order.read", "customer.read", "analytics.read"
        ]
    }
}

class AdminAuthManager:
    def __init__(self, secret_key: str = "your-secret-key-change-in-production"):
        self.secret_key = secret_key
        
    def hash_password(self, password: str) -> str:
        """Hash password using SHA256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def verify_password(self, password: str, hashed: str) -> bool:
        """Verify password against hash"""
        return self.hash_password(password) == hashed
    
    def create_access_token(self, admin_user: dict, expires_delta: Optional[timedelta] = None) -> str:
        """Create JWT access token for admin user"""
        if expires_delta:
            expire = datetime.now(timezone.utc) + expires_delta
        else:
            expire = datetime.now(timezone.utc) + timedelta(hours=24)
            
        to_encode = {
            "sub": admin_user["id"],
            "email": admin_user["email"], 
            "role": admin_user["role_id"],
            "permissions": admin_user["permissions"],
            "exp": expire,
            "type": "admin"
        }
        
        return jwt.encode(to_encode, self.secret_key, algorithm="HS256")
    
    def verify_token(self, token: str) -> dict:
        """Verify and decode JWT token"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=["HS256"])
            if payload.get("type") != "admin":
                raise HTTPException(status_code=401, detail="Invalid token type")
            return payload
        except jwt.ExpiredSignatureError:
            raise HTTPException(status_code=401, detail="Token expired")
        except jwt.JWTError:
            raise HTTPException(status_code=401, detail="Invalid token")

# Global auth manager instance
auth_manager = AdminAuthManager()

def get_current_admin(authorization: Optional[str] = Header(None)):
    """Get current authenticated admin user"""
    if not authorization:
        raise HTTPException(status_code=401, detail="Authorization header missing")
    
    try:
        # Extract token from "Bearer <token>"
        scheme, token = authorization.split()
        if scheme.lower() != "bearer":
            raise HTTPException(status_code=401, detail="Invalid authentication scheme")
    except ValueError:
        raise HTTPException(status_code=401, detail="Invalid authorization header format")
    
    return auth_manager.verify_token(token)

def require_permissions(required_permissions: List[str]):
    """Decorator to require specific permissions"""
    def permission_checker(current_admin: dict = Depends(get_current_admin)):
        admin_permissions = current_admin.get("permissions", [])
        
        # Check if admin has required permissions
        for permission in required_permissions:
            if permission not in admin_permissions:
                raise HTTPException(
                    status_code=403, 
                    detail=f"Insufficient permissions. Required: {', '.join(required_permissions)}"
                )
        
        return current_admin
    
    return permission_checker

def require_role(required_roles: List[str]):
    """Decorator to require specific roles"""
    def role_checker(current_admin: dict = Depends(get_current_admin)):
        admin_role = current_admin.get("role")
        
        if admin_role not in required_roles:
            raise HTTPException(
                status_code=403,
                detail=f"Insufficient role. Required: {', '.join(required_roles)}"
            )
        
        return current_admin
    
    return role_checker

# Permission helpers
def can_create_product(current_admin: dict = Depends(get_current_admin)):
    return require_permissions(["product.create"])(current_admin)

def can_manage_users(current_admin: dict = Depends(get_current_admin)):
    return require_permissions(["admin.create", "admin.update"])(current_admin)

def can_view_analytics(current_admin: dict = Depends(get_current_admin)):
    return require_permissions(["analytics.read"])(current_admin)

def can_manage_orders(current_admin: dict = Depends(get_current_admin)):
    return require_permissions(["order.update"])(current_admin)

def is_super_admin(current_admin: dict = Depends(get_current_admin)):
    return require_role(["super_admin"])(current_admin)