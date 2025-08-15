"""
Truly Rural Website Module
Main informational website with story-driven content
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, List
from datetime import datetime, timezone
import uuid

from module_system import BaseModule, Module, ModuleType, ModuleStatus, WebsiteTemplate

class TrulyRuralConfig(BaseModel):
    branding: Dict[str, Any] = {
        "company_name": "Truly Rural",
        "tagline": "Empowering rural communities",
        "primary_color": "#10b981",
        "secondary_color": "#064e3b",
        "logo_url": "",
        "favicon_url": ""
    }
    content: Dict[str, Any] = {
        "hero_title": "Empowering Rural Communities",
        "hero_subtitle": "Through ethical sourcing, sustainable practices, and meaningful partnerships",
        "mission_statement": "Creating lasting positive change in rural communities worldwide",
        "impact_stats": {
            "artisans_empowered": "500+",
            "villages_connected": "50+",
            "products_sold": "10,000+",
            "community_impact": "$2M+"
        }
    }
    features: Dict[str, Any] = {
        "contact_form": True,
        "newsletter_signup": True,
        "social_media_links": True,
        "brand_showcase": True
    }

class TrulyRuralModule(BaseModule):
    """Truly Rural website module implementation"""
    
    def __init__(self, config: Dict[str, Any] = None):
        super().__init__(config)
        self.module_config = TrulyRuralConfig(**(config or {}))
    
    def get_module_info(self) -> Module:
        return Module(
            id="truly_rural",
            name="Truly Rural Website",
            version="1.0.0",
            type=ModuleType.WEBSITE,
            status=ModuleStatus.ACTIVE,
            dependencies=["analytics", "content_management"],
            config_schema={
                "branding": {
                    "company_name": "string",
                    "tagline": "string", 
                    "primary_color": "string",
                    "secondary_color": "string"
                },
                "content": {
                    "hero_title": "string",
                    "hero_subtitle": "string",
                    "mission_statement": "string"
                },
                "features": {
                    "contact_form": "boolean",
                    "newsletter_signup": "boolean"
                }
            },
            config_values=self.module_config.model_dump(),
            permissions=["view_public_content", "submit_contact_form", "subscribe_newsletter"],
            api_endpoints=[
                "/api/truly-rural/config",
                "/api/truly-rural/content",
                "/api/truly-rural/stats"
            ],
            frontend_routes=[
                "/",
                "/about",
                "/impact", 
                "/contact"
            ],
            database_collections=["contact_inquiries", "newsletter", "company_info"]
        )
    
    def setup_routes(self):
        """Setup API routes for Truly Rural"""
        
        @self.router.get("/config")
        async def get_truly_rural_config():
            """Get Truly Rural website configuration"""
            return {
                "branding": self.module_config.branding,
                "content": self.module_config.content,
                "features": self.module_config.features
            }
        
        @self.router.get("/content/{section}")
        async def get_content_section(section: str):
            """Get content for a specific section"""
            try:
                # Get from database if available
                if hasattr(self, 'database') and self.database is not None:
                    content = await self.database.company_info.find_one({"section": section})
                    if content:
                        content.pop('_id', None)
                        return {"data": content}
                
                # Fallback to default content
                if section == "hero":
                    return {
                        "data": {
                            "section": "hero",
                            "content": {
                                "title": self.module_config.content["hero_title"],
                                "subtitle": self.module_config.content["hero_subtitle"],
                                "cta_primary": "Explore Our Brands",
                                "cta_secondary": "Our Story"
                            }
                        }
                    }
                elif section == "stats":
                    return {
                        "data": {
                            "section": "stats", 
                            "content": self.module_config.content["impact_stats"]
                        }
                    }
                else:
                    raise HTTPException(status_code=404, detail=f"Section '{section}' not found")
                    
            except Exception as e:
                raise HTTPException(status_code=500, detail=f"Failed to fetch content: {str(e)}")
        
        @self.router.get("/stats")
        async def get_impact_stats():
            """Get impact statistics"""
            return {
                "data": self.module_config.content["impact_stats"]
            }
    
    async def initialize(self, database):
        """Initialize Truly Rural module"""
        self.database = database
        
        # Create default company info if not exists
        try:
            existing = await database.company_info.find_one({"section": "hero"})
            if not existing:
                default_data = [
                    {
                        "id": str(uuid.uuid4()),
                        "section": "hero",
                        "content": {
                            "title": self.module_config.content["hero_title"],
                            "subtitle": self.module_config.content["hero_subtitle"],
                            "cta_primary": "Explore Our Brands",
                            "cta_secondary": "Our Story"
                        },
                        "updated_at": datetime.now(timezone.utc)
                    },
                    {
                        "id": str(uuid.uuid4()),
                        "section": "stats",
                        "content": self.module_config.content["impact_stats"],
                        "updated_at": datetime.now(timezone.utc)
                    }
                ]
                await database.company_info.insert_many(default_data)
                print("Truly Rural default content initialized")
        except Exception as e:
            print(f"Error initializing Truly Rural content: {e}")
    
    async def activate(self) -> bool:
        """Activate Truly Rural module"""
        print("Truly Rural module activated")
        return True
    
    async def deactivate(self) -> bool:
        """Deactivate Truly Rural module"""
        print("Truly Rural module deactivated")
        return True

class TrulyRuralTemplate(WebsiteTemplate):
    """Truly Rural website template"""
    
    def get_template_info(self) -> Dict[str, Any]:
        return {
            "id": "truly_rural_template",
            "name": "Truly Rural Template",
            "description": "Story-driven informational website for social impact organizations",
            "version": "1.0.0",
            "author": "Truly Rural Team",
            "category": "non_profit",
            "features": [
                "Hero section with mission statement",
                "Impact statistics showcase", 
                "Brand/subsidiary showcase",
                "Contact form integration",
                "Newsletter signup",
                "Responsive design"
            ]
        }
    
    def get_default_pages(self) -> List[Dict[str, Any]]:
        return [
            {
                "id": str(uuid.uuid4()),
                "title": "Home",
                "slug": "/",
                "template": "homepage",
                "status": "published",
                "content": {
                    "sections": ["hero", "impact", "brands", "stats", "contact", "newsletter"]
                },
                "created_at": datetime.now(timezone.utc)
            },
            {
                "id": str(uuid.uuid4()),
                "title": "About Us", 
                "slug": "/about",
                "template": "about",
                "status": "published",
                "content": {
                    "sections": ["mission", "team", "history", "values"]
                },
                "created_at": datetime.now(timezone.utc)
            },
            {
                "id": str(uuid.uuid4()),
                "title": "Our Impact",
                "slug": "/impact", 
                "template": "impact",
                "status": "published",
                "content": {
                    "sections": ["stats", "stories", "partnerships", "goals"]
                },
                "created_at": datetime.now(timezone.utc)
            },
            {
                "id": str(uuid.uuid4()),
                "title": "Contact",
                "slug": "/contact",
                "template": "contact", 
                "status": "published",
                "content": {
                    "sections": ["contact_form", "office_info", "faq"]
                },
                "created_at": datetime.now(timezone.utc)
            }
        ]
    
    def get_required_modules(self) -> List[str]:
        return ["analytics", "content_management"]

# Module instance
truly_rural_module = TrulyRuralModule()
truly_rural_template = TrulyRuralTemplate()