"""
Comprehensive Admin API Endpoints
Complete enterprise-grade admin functionality
"""

from fastapi import APIRouter, HTTPException, Depends, Request, UploadFile, File, Form, Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any, Union
from datetime import datetime, timezone, timedelta
import uuid
import json
import os
from admin_core import (
    AdminUser, UserRole, Permission, Website, AdminSettings, ActivityLog,
    admin_core_service, get_current_admin_user, require_permission
)
from content_manager import (
    ContentComponent, Page, MediaFile, Template, ComponentType,
    content_manager_service
)
from analytics import track_user_event, track_business_event, EventType

# Create admin router
admin_router = APIRouter(prefix="/api/admin", tags=["Admin"])

# Request/Response Models

class AdminUserCreate(BaseModel):
    email: str
    name: str
    role: UserRole
    permissions: List[str] = []
    phone: Optional[str] = None
    department: Optional[str] = None

class AdminUserUpdate(BaseModel):
    name: Optional[str] = None
    role: Optional[UserRole] = None
    permissions: Optional[List[str]] = None
    is_active: Optional[bool] = None
    phone: Optional[str] = None
    department: Optional[str] = None

class WebsiteCreate(BaseModel):
    name: str
    domain: str
    type: str
    template_id: Optional[str] = None
    settings: Dict[str, Any] = {}
    branding: Dict[str, Any] = {}

class SettingsUpdate(BaseModel):
    category: str
    settings: Dict[str, Any]

class PageCreate(BaseModel):
    website_id: str
    slug: str
    title: str
    meta_description: Optional[str] = None
    meta_keywords: Optional[str] = None

class PageUpdate(BaseModel):
    title: Optional[str] = None
    meta_description: Optional[str] = None
    meta_keywords: Optional[str] = None
    status: Optional[str] = None
    components: Optional[List[ContentComponent]] = None

# USER MANAGEMENT ENDPOINTS

@admin_router.get("/users", dependencies=[Depends(require_permission("user.read"))])
async def get_admin_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    role: Optional[UserRole] = None,
    is_active: Optional[bool] = None,
    current_user: AdminUser = Depends(get_current_admin_user)
):
    """Get all admin users with pagination and filtering"""
    try:
        # Build query filter
        query_filter = {}
        if role:
            query_filter["role"] = role
        if is_active is not None:
            query_filter["is_active"] = is_active
        
        # Get users
        users_cursor = admin_core_service.database.admin_users.find(query_filter).skip(skip).limit(limit)
        users_list = await users_cursor.to_list(length=limit)
        
        # Remove sensitive data and _id
        for user in users_list:
            user.pop('_id', None)
            # Don't return password hash if it exists
        
        # Get total count
        total_count = await admin_core_service.database.admin_users.count_documents(query_filter)
        
        return {
            "data": users_list,
            "total": total_count,
            "skip": skip,
            "limit": limit
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch users: {str(e)}")

@admin_router.post("/users", dependencies=[Depends(require_permission("user.create"))])
async def create_admin_user(
    user_data: AdminUserCreate,
    request: Request,
    current_user: AdminUser = Depends(get_current_admin_user)
):
    """Create new admin user"""
    try:
        # Check if email already exists
        existing_user = await admin_core_service.database.admin_users.find_one({"email": user_data.email})
        if existing_user:
            raise HTTPException(status_code=409, detail="Email already exists")
        
        # Create new user
        new_user = AdminUser(
            **user_data.model_dump(),
            created_by=current_user.id
        )
        
        # Save to database
        await admin_core_service.database.admin_users.insert_one(new_user.model_dump())
        
        # Log activity
        await admin_core_service.log_activity(
            user_id=current_user.id,
            action="create",
            resource_type="user",
            resource_id=new_user.id,
            details={"email": new_user.email, "role": new_user.role},
            request=request
        )
        
        return {"message": "User created successfully", "id": new_user.id}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create user: {str(e)}")

@admin_router.put("/users/{user_id}", dependencies=[Depends(require_permission("user.update"))])
async def update_admin_user(
    user_id: str,
    user_data: AdminUserUpdate,
    request: Request,
    current_user: AdminUser = Depends(get_current_admin_user)
):
    """Update admin user"""
    try:
        # Get current user data
        existing_user = await admin_core_service.database.admin_users.find_one({"id": user_id})
        if not existing_user:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Prepare update data
        update_data = {k: v for k, v in user_data.model_dump().items() if v is not None}
        update_data["updated_at"] = datetime.now(timezone.utc)
        
        # Update user
        result = await admin_core_service.database.admin_users.update_one(
            {"id": user_id},
            {"$set": update_data}
        )
        
        if result.modified_count > 0:
            # Log activity
            await admin_core_service.log_activity(
                user_id=current_user.id,
                action="update",
                resource_type="user",
                resource_id=user_id,
                details=update_data,
                request=request
            )
            
            return {"message": "User updated successfully"}
        else:
            return {"message": "No changes made"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update user: {str(e)}")

@admin_router.delete("/users/{user_id}", dependencies=[Depends(require_permission("user.delete"))])
async def delete_admin_user(
    user_id: str,
    request: Request,
    current_user: AdminUser = Depends(get_current_admin_user)
):
    """Delete admin user"""
    try:
        # Prevent self-deletion
        if user_id == current_user.id:
            raise HTTPException(status_code=400, detail="Cannot delete your own account")
        
        # Get user before deletion
        user_to_delete = await admin_core_service.database.admin_users.find_one({"id": user_id})
        if not user_to_delete:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Delete user
        result = await admin_core_service.database.admin_users.delete_one({"id": user_id})
        
        if result.deleted_count > 0:
            # Log activity
            await admin_core_service.log_activity(
                user_id=current_user.id,
                action="delete",
                resource_type="user",
                resource_id=user_id,
                details={"email": user_to_delete.get("email")},
                request=request
            )
            
            return {"message": "User deleted successfully"}
        else:
            raise HTTPException(status_code=404, detail="User not found")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete user: {str(e)}")

# WEBSITE MANAGEMENT ENDPOINTS

@admin_router.get("/websites", dependencies=[Depends(require_permission("website.read"))])
async def get_websites(
    current_user: AdminUser = Depends(get_current_admin_user)
):
    """Get all websites"""
    try:
        websites_cursor = admin_core_service.database.websites.find().sort("created_at", -1)
        websites_list = await websites_cursor.to_list(length=None)
        
        # Remove _id field
        for website in websites_list:
            website.pop('_id', None)
        
        return {"data": websites_list}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch websites: {str(e)}")

@admin_router.post("/websites", dependencies=[Depends(require_permission("website.create"))])
async def create_website(
    website_data: WebsiteCreate,
    request: Request,
    current_user: AdminUser = Depends(get_current_admin_user)
):
    """Create new website"""
    try:
        # Check if domain already exists
        existing_website = await admin_core_service.database.websites.find_one({"domain": website_data.domain})
        if existing_website:
            raise HTTPException(status_code=409, detail="Domain already exists")
        
        # Create new website
        new_website = Website(**website_data.model_dump())
        
        # Save to database
        await admin_core_service.database.websites.insert_one(new_website.model_dump())
        
        # Log activity
        await admin_core_service.log_activity(
            user_id=current_user.id,
            action="create",
            resource_type="website",
            resource_id=new_website.id,
            details={"name": new_website.name, "domain": new_website.domain},
            request=request
        )
        
        return {"message": "Website created successfully", "id": new_website.id}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create website: {str(e)}")

# CONTENT MANAGEMENT ENDPOINTS

@admin_router.get("/pages/{website_id}", dependencies=[Depends(require_permission("content.read"))])
async def get_website_pages(
    website_id: str,
    current_user: AdminUser = Depends(get_current_admin_user)
):
    """Get all pages for a website"""
    try:
        pages_cursor = content_manager_service.database.pages.find({"website_id": website_id})
        pages_list = await pages_cursor.to_list(length=None)
        
        # Remove _id field
        for page in pages_list:
            page.pop('_id', None)
        
        return {"data": pages_list}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch pages: {str(e)}")

@admin_router.post("/pages", dependencies=[Depends(require_permission("content.create"))])
async def create_page(
    page_data: PageCreate,
    request: Request,
    current_user: AdminUser = Depends(get_current_admin_user)
):
    """Create new page"""
    try:
        # Check if page slug already exists for this website
        existing_page = await content_manager_service.database.pages.find_one({
            "website_id": page_data.website_id,
            "slug": page_data.slug
        })
        if existing_page:
            raise HTTPException(status_code=409, detail="Page slug already exists for this website")
        
        # Create new page
        new_page = Page(
            **page_data.model_dump(),
            created_by=current_user.id
        )
        
        # Save to database
        await content_manager_service.database.pages.insert_one(new_page.model_dump())
        
        # Log activity
        await admin_core_service.log_activity(
            user_id=current_user.id,
            action="create",
            resource_type="page",
            resource_id=new_page.id,
            details={"title": new_page.title, "slug": new_page.slug},
            request=request
        )
        
        return {"message": "Page created successfully", "id": new_page.id}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create page: {str(e)}")

@admin_router.put("/pages/{page_id}", dependencies=[Depends(require_permission("content.update"))])
async def update_page(
    page_id: str,
    page_data: PageUpdate,
    request: Request,
    current_user: AdminUser = Depends(get_current_admin_user)
):
    """Update page"""
    try:
        # Prepare update data
        update_data = {k: v for k, v in page_data.model_dump().items() if v is not None}
        update_data["updated_at"] = datetime.now(timezone.utc)
        update_data["updated_by"] = current_user.id
        
        # Convert components to dict if provided
        if "components" in update_data:
            update_data["components"] = [comp.model_dump() for comp in update_data["components"]]
        
        # Update page
        result = await content_manager_service.database.pages.update_one(
            {"id": page_id},
            {"$set": update_data}
        )
        
        if result.modified_count > 0:
            # Log activity
            await admin_core_service.log_activity(
                user_id=current_user.id,
                action="update",
                resource_type="page",
                resource_id=page_id,
                details={"updated_fields": list(update_data.keys())},
                request=request
            )
            
            return {"message": "Page updated successfully"}
        else:
            return {"message": "No changes made"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update page: {str(e)}")

# MEDIA MANAGEMENT ENDPOINTS

@admin_router.post("/media/upload", dependencies=[Depends(require_permission("content.update"))])
async def upload_media(
    file: UploadFile = File(...),
    folder: str = Form("uploads"),
    alt_text: str = Form(None),
    request: Request = None,
    current_user: AdminUser = Depends(get_current_admin_user)
):
    """Upload media file"""
    try:
        # Upload file
        media_file = await content_manager_service.upload_media_file(
            file=file,
            folder=folder,
            uploaded_by=current_user.id
        )
        
        # Update alt text if provided
        if alt_text:
            await content_manager_service.database.media_files.update_one(
                {"id": media_file.id},
                {"$set": {"alt_text": alt_text}}
            )
        
        # Log activity
        await admin_core_service.log_activity(
            user_id=current_user.id,
            action="create",
            resource_type="media",
            resource_id=media_file.id,
            details={"filename": media_file.filename, "size": media_file.size},
            request=request
        )
        
        return {
            "message": "File uploaded successfully",
            "file": media_file.model_dump()
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to upload file: {str(e)}")

@admin_router.get("/media", dependencies=[Depends(require_permission("content.read"))])
async def get_media_files(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    file_type: Optional[str] = None,
    folder: Optional[str] = None,
    current_user: AdminUser = Depends(get_current_admin_user)
):
    """Get media files with pagination and filtering"""
    try:
        # Build query filter
        query_filter = {}
        if file_type:
            query_filter["file_type"] = file_type
        if folder:
            query_filter["folder"] = folder
        
        # Get media files
        media_cursor = content_manager_service.database.media_files.find(query_filter).sort("created_at", -1).skip(skip).limit(limit)
        media_list = await media_cursor.to_list(length=limit)
        
        # Remove _id field
        for media in media_list:
            media.pop('_id', None)
        
        # Get total count
        total_count = await content_manager_service.database.media_files.count_documents(query_filter)
        
        return {
            "data": media_list,
            "total": total_count,
            "skip": skip,
            "limit": limit
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch media files: {str(e)}")

# SETTINGS MANAGEMENT ENDPOINTS

@admin_router.get("/settings", dependencies=[Depends(require_permission("settings.read"))])
async def get_settings(
    category: Optional[str] = None,
    current_user: AdminUser = Depends(get_current_admin_user)
):
    """Get system settings"""
    try:
        # Build query filter
        query_filter = {}
        if category:
            query_filter["category"] = category
        
        # Get settings
        settings_cursor = admin_core_service.database.admin_settings.find(query_filter)
        settings_list = await settings_cursor.to_list(length=None)
        
        # Remove _id field and organize by category
        settings_by_category = {}
        for setting in settings_list:
            setting.pop('_id', None)
            cat = setting["category"]
            if cat not in settings_by_category:
                settings_by_category[cat] = {}
            settings_by_category[cat][setting["key"]] = {
                "value": setting["value"],
                "description": setting["description"],
                "is_public": setting["is_public"],
                "updated_at": setting["updated_at"]
            }
        
        return {"data": settings_by_category}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch settings: {str(e)}")

@admin_router.put("/settings", dependencies=[Depends(require_permission("settings.update"))])
async def update_settings(
    settings_data: SettingsUpdate,
    request: Request,
    current_user: AdminUser = Depends(get_current_admin_user)
):
    """Update system settings"""
    try:
        updated_count = 0
        
        for key, value in settings_data.settings.items():
            # Update or create setting
            result = await admin_core_service.database.admin_settings.update_one(
                {"category": settings_data.category, "key": key},
                {
                    "$set": {
                        "value": value,
                        "updated_at": datetime.now(timezone.utc),
                        "updated_by": current_user.id
                    }
                }
            )
            
            if result.modified_count > 0:
                updated_count += 1
        
        # Log activity
        await admin_core_service.log_activity(
            user_id=current_user.id,
            action="update",
            resource_type="settings",
            details={
                "category": settings_data.category,
                "updated_keys": list(settings_data.settings.keys())
            },
            request=request
        )
        
        return {
            "message": f"Updated {updated_count} settings successfully",
            "category": settings_data.category
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update settings: {str(e)}")

# ACTIVITY LOG ENDPOINTS

@admin_router.get("/activity-logs", dependencies=[Depends(require_permission("user.read"))])
async def get_activity_logs(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    user_id: Optional[str] = None,
    action: Optional[str] = None,
    resource_type: Optional[str] = None,
    days: int = Query(7, ge=1, le=90),
    current_user: AdminUser = Depends(get_current_admin_user)
):
    """Get activity logs with filtering"""
    try:
        # Build query filter
        query_filter = {
            "timestamp": {
                "$gte": datetime.now(timezone.utc) - timedelta(days=days)
            }
        }
        
        if user_id:
            query_filter["user_id"] = user_id
        if action:
            query_filter["action"] = action
        if resource_type:
            query_filter["resource_type"] = resource_type
        
        # Get activity logs
        logs_cursor = admin_core_service.database.activity_logs.find(query_filter).sort("timestamp", -1).skip(skip).limit(limit)
        logs_list = await logs_cursor.to_list(length=limit)
        
        # Remove _id field
        for log in logs_list:
            log.pop('_id', None)
        
        # Get total count
        total_count = await admin_core_service.database.activity_logs.count_documents(query_filter)
        
        return {
            "data": logs_list,
            "total": total_count,
            "skip": skip,
            "limit": limit
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch activity logs: {str(e)}")

# DASHBOARD OVERVIEW ENDPOINTS

@admin_router.get("/dashboard/overview", dependencies=[Depends(require_permission("analytics.read"))])
async def get_dashboard_overview(
    current_user: AdminUser = Depends(get_current_admin_user)
):
    """Get admin dashboard overview"""
    try:
        # Get basic counts
        total_users = await admin_core_service.database.admin_users.count_documents({"is_active": True})
        total_websites = await admin_core_service.database.websites.count_documents({"status": "active"})
        total_pages = await content_manager_service.database.pages.count_documents({"status": "published"})
        total_media = await content_manager_service.database.media_files.count_documents({})
        
        # Get recent activity (last 24 hours)
        yesterday = datetime.now(timezone.utc) - timedelta(hours=24)
        recent_activity = await admin_core_service.database.activity_logs.count_documents({
            "timestamp": {"$gte": yesterday}
        })
        
        # Get system health info
        try:
            await admin_core_service.database.command("ping")
            db_status = "healthy"
        except:
            db_status = "unhealthy"
        
        return {
            "overview": {
                "total_users": total_users,
                "total_websites": total_websites,
                "total_pages": total_pages,
                "total_media": total_media,
                "recent_activity": recent_activity,
                "system_status": {
                    "database": db_status,
                    "api": "healthy"
                }
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch dashboard overview: {str(e)}")

# PERMISSIONS ENDPOINTS

@admin_router.get("/permissions", dependencies=[Depends(require_permission("user.permissions"))])
async def get_permissions(
    category: Optional[str] = None,
    current_user: AdminUser = Depends(get_current_admin_user)
):
    """Get all available permissions"""
    try:
        # Build query filter
        query_filter = {}
        if category:
            query_filter["category"] = category
        
        # Get permissions
        permissions_cursor = admin_core_service.database.permissions.find(query_filter)
        permissions_list = await permissions_cursor.to_list(length=None)
        
        # Remove _id field and organize by category
        permissions_by_category = {}
        for permission in permissions_list:
            permission.pop('_id', None)
            cat = permission["category"]
            if cat not in permissions_by_category:
                permissions_by_category[cat] = []
            permissions_by_category[cat].append(permission)
        
        return {"data": permissions_by_category}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch permissions: {str(e)}")

# TEMPLATES ENDPOINTS

@admin_router.get("/templates", dependencies=[Depends(require_permission("content.read"))])
async def get_templates(
    category: Optional[str] = None,
    current_user: AdminUser = Depends(get_current_admin_user)
):
    """Get available templates"""
    try:
        # Build query filter
        query_filter = {}
        if category:
            query_filter["category"] = category
        
        # Get templates
        templates_cursor = content_manager_service.database.templates.find(query_filter)
        templates_list = await templates_cursor.to_list(length=None)
        
        # Remove _id field
        for template in templates_list:
            template.pop('_id', None)
        
        return {"data": templates_list}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch templates: {str(e)}")

# Export the router
def get_admin_router():
    return admin_router