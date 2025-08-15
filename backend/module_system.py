"""
Modular Architecture System
Enables pluggable modules for websites, features, and integrations
"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any, Union
from datetime import datetime, timezone
import uuid
import json
import os
from enum import Enum
from abc import ABC, abstractmethod

class ModuleType(str, Enum):
    WEBSITE = "website"
    FEATURE = "feature"
    INTEGRATION = "integration"
    THEME = "theme"
    PAYMENT = "payment"
    ANALYTICS = "analytics"

class ModuleStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    INSTALLED = "installed"
    ERROR = "error"

class Module(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    version: str
    type: ModuleType
    status: ModuleStatus = ModuleStatus.INSTALLED
    dependencies: List[str] = []
    config_schema: Dict[str, Any] = {}
    config_values: Dict[str, Any] = {}
    permissions: List[str] = []
    api_endpoints: List[str] = []
    frontend_routes: List[str] = []
    database_collections: List[str] = []
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    created_by: Optional[str] = None

class WebsiteModule(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    slug: str  # URL identifier
    template_id: str
    domain: str
    status: str = "active"
    modules: List[str] = []  # List of enabled module IDs
    config: Dict[str, Any] = {}
    branding: Dict[str, Any] = {}
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

# Abstract Base Classes for Modules

class BaseModule(ABC):
    """Base class for all modules"""
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.router = APIRouter()
        self.setup_routes()
    
    @abstractmethod
    def get_module_info(self) -> Module:
        """Return module information"""
        pass
    
    @abstractmethod
    def setup_routes(self):
        """Setup API routes for this module"""
        pass
    
    @abstractmethod
    async def initialize(self, database):
        """Initialize module with database connection"""
        pass
    
    @abstractmethod
    async def activate(self) -> bool:
        """Activate the module"""
        pass
    
    @abstractmethod
    async def deactivate(self) -> bool:
        """Deactivate the module"""
        pass
    
    def get_router(self) -> APIRouter:
        """Get the API router for this module"""
        return self.router

class WebsiteTemplate(ABC):
    """Base class for website templates"""
    
    @abstractmethod
    def get_template_info(self) -> Dict[str, Any]:
        """Return template information"""
        pass
    
    @abstractmethod
    def get_default_pages(self) -> List[Dict[str, Any]]:
        """Return default pages for this template"""
        pass
    
    @abstractmethod
    def get_required_modules(self) -> List[str]:
        """Return required modules for this template"""
        pass

class FeatureModule(BaseModule):
    """Base class for feature modules (analytics, payments, etc.)"""
    
    @abstractmethod
    def get_frontend_components(self) -> List[Dict[str, Any]]:
        """Return frontend components provided by this module"""
        pass

class IntegrationModule(BaseModule):
    """Base class for third-party integrations"""
    
    @abstractmethod
    def get_webhook_endpoints(self) -> List[str]:
        """Return webhook endpoints for this integration"""
        pass

# Module Registry

class ModuleRegistry:
    def __init__(self):
        self.modules: Dict[str, BaseModule] = {}
        self.website_templates: Dict[str, WebsiteTemplate] = {}
        self.database = None
    
    async def initialize(self, database):
        """Initialize module registry with database"""
        self.database = database
        await self.create_indexes()
        await self.load_installed_modules()
    
    async def create_indexes(self):
        """Create database indexes for module system"""
        try:
            # Modules collection indexes
            await self.database.modules.create_index([("name", 1), ("version", 1)], unique=True)
            await self.database.modules.create_index([("type", 1)])
            await self.database.modules.create_index([("status", 1)])
            
            # Website modules indexes
            await self.database.website_modules.create_index([("slug", 1)], unique=True)
            await self.database.website_modules.create_index([("domain", 1)], unique=True)
            await self.database.website_modules.create_index([("template_id", 1)])
            
            print("Module system indexes created successfully")
        except Exception as e:
            print(f"Error creating module indexes: {e}")
    
    def register_module(self, module_id: str, module: BaseModule):
        """Register a module"""
        self.modules[module_id] = module
        print(f"Module registered: {module_id}")
    
    def register_website_template(self, template_id: str, template: WebsiteTemplate):
        """Register a website template"""
        self.website_templates[template_id] = template
        print(f"Website template registered: {template_id}")
    
    async def install_module(self, module: Module) -> bool:
        """Install a module"""
        try:
            # Check dependencies
            for dep in module.dependencies:
                if not await self.is_module_available(dep):
                    raise Exception(f"Dependency not available: {dep}")
            
            # Save to database
            await self.database.modules.insert_one(module.model_dump())
            
            # Initialize if it's a registered module
            if module.id in self.modules:
                await self.modules[module.id].initialize(self.database)
            
            print(f"Module installed: {module.name}")
            return True
        except Exception as e:
            print(f"Error installing module {module.name}: {e}")
            return False
    
    async def activate_module(self, module_id: str) -> bool:
        """Activate a module"""
        try:
            if module_id in self.modules:
                success = await self.modules[module_id].activate()
                if success:
                    await self.database.modules.update_one(
                        {"id": module_id},
                        {"$set": {"status": ModuleStatus.ACTIVE, "updated_at": datetime.now(timezone.utc)}}
                    )
                return success
            return False
        except Exception as e:
            print(f"Error activating module {module_id}: {e}")
            return False
    
    async def deactivate_module(self, module_id: str) -> bool:
        """Deactivate a module"""
        try:
            if module_id in self.modules:
                success = await self.modules[module_id].deactivate()
                if success:
                    await self.database.modules.update_one(
                        {"id": module_id},
                        {"$set": {"status": ModuleStatus.INACTIVE, "updated_at": datetime.now(timezone.utc)}}
                    )
                return success
            return False
        except Exception as e:
            print(f"Error deactivating module {module_id}: {e}")
            return False
    
    async def is_module_available(self, module_id: str) -> bool:
        """Check if module is available"""
        if self.database is not None:
            module = await self.database.modules.find_one({"id": module_id})
            return module is not None
        return False
    
    async def get_active_modules(self) -> List[Module]:
        """Get all active modules"""
        try:
            if self.database is not None:
                modules_cursor = self.database.modules.find({"status": ModuleStatus.ACTIVE})
                modules_list = await modules_cursor.to_list(length=None)
                
                # Remove _id field
                for module in modules_list:
                    module.pop('_id', None)
                
                return [Module(**module) for module in modules_list]
            return []
        except Exception as e:
            print(f"Error getting active modules: {e}")
            return []
    
    async def create_website(self, website_data: WebsiteModule) -> bool:
        """Create a new website from template"""
        try:
            # Check if template exists
            if website_data.template_id not in self.website_templates:
                raise Exception(f"Template not found: {website_data.template_id}")
            
            template = self.website_templates[website_data.template_id]
            
            # Get required modules for template
            required_modules = template.get_required_modules()
            website_data.modules.extend(required_modules)
            
            # Save website
            await self.database.website_modules.insert_one(website_data.model_dump())
            
            # Create default pages from template
            default_pages = template.get_default_pages()
            for page_data in default_pages:
                page_data["website_id"] = website_data.id
                await self.database.pages.insert_one(page_data)
            
            print(f"Website created: {website_data.name}")
            return True
        except Exception as e:
            print(f"Error creating website: {e}")
            return False
    
    async def load_installed_modules(self):
        """Load installed modules from database"""
        try:
            if self.database is not None:
                modules_cursor = self.database.modules.find({})
                modules_list = await modules_cursor.to_list(length=None)
                print(f"Loaded {len(modules_list)} installed modules")
        except Exception as e:
            print(f"Error loading installed modules: {e}")
    
    def get_all_routes(self) -> List[APIRouter]:
        """Get all API routes from active modules"""
        routes = []
        for module in self.modules.values():
            routes.append(module.get_router())
        return routes

# Global module registry
module_registry = ModuleRegistry()

# Decorator for module routes
def module_route(module_id: str):
    """Decorator to register routes for a specific module"""
    def decorator(func):
        func._module_id = module_id
        return func
    return decorator