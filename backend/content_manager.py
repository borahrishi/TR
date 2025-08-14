"""
Visual Content Management System
Drag-and-drop page builder and content management
"""

from fastapi import APIRouter, HTTPException, Depends, Request, UploadFile, File
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any, Union
from datetime import datetime, timezone
import uuid
import json
import os
from enum import Enum
from admin_core import AdminUser, get_current_admin_user, require_permission, admin_core_service

# Content Management Models

class ComponentType(str, Enum):
    TEXT = "text"
    IMAGE = "image"
    VIDEO = "video"
    BUTTON = "button"
    HERO_SECTION = "hero_section"
    FEATURE_GRID = "feature_grid"
    TESTIMONIAL = "testimonial"
    CONTACT_FORM = "contact_form"
    NEWSLETTER_SIGNUP = "newsletter_signup"
    PRODUCT_SHOWCASE = "product_showcase"
    PRICING_TABLE = "pricing_table"
    FAQ_SECTION = "faq_section"
    GALLERY = "gallery"
    MAP = "map"
    SOCIAL_FEED = "social_feed"
    CUSTOM_HTML = "custom_html"

class ContentComponent(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    type: ComponentType
    title: str
    settings: Dict[str, Any] = {}
    content: Dict[str, Any] = {}
    styles: Dict[str, Any] = {}
    is_active: bool = True
    order: int = 0
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class Page(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    website_id: str
    slug: str
    title: str
    meta_description: Optional[str] = None
    meta_keywords: Optional[str] = None
    status: str = "draft"  # draft, published, archived
    components: List[ContentComponent] = []
    seo_settings: Dict[str, Any] = {}
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    created_by: Optional[str] = None
    updated_by: Optional[str] = None

class MediaFile(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    filename: str
    original_filename: str
    file_type: str  # image, video, document
    mime_type: str
    size: int
    url: str
    alt_text: Optional[str] = None
    tags: List[str] = []
    folder: str = "uploads"
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    uploaded_by: Optional[str] = None

class Template(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    description: str
    category: str  # page, section, component
    preview_image: str
    components: List[ContentComponent] = []
    is_premium: bool = False
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

# Content Manager Service

class ContentManagerService:
    def __init__(self):
        self.database = None
        self.upload_directory = "/app/uploads"
        self.max_file_size = 10 * 1024 * 1024  # 10MB
        
    async def initialize(self, database):
        """Initialize content manager service"""
        self.database = database
        await self.create_indexes()
        await self.setup_default_templates()
        await self.setup_default_content()
        
        # Create upload directory
        os.makedirs(self.upload_directory, exist_ok=True)
        
    async def create_indexes(self):
        """Create database indexes for content collections"""
        try:
            # Pages indexes
            await self.database.pages.create_index([("website_id", 1), ("slug", 1)], unique=True)
            await self.database.pages.create_index([("status", 1)])
            await self.database.pages.create_index([("updated_at", -1)])
            
            # Media files indexes
            await self.database.media_files.create_index([("file_type", 1)])
            await self.database.media_files.create_index([("folder", 1)])
            await self.database.media_files.create_index([("created_at", -1)])
            
            # Templates indexes
            await self.database.templates.create_index([("category", 1)])
            await self.database.templates.create_index([("is_premium", 1)])
            
            print("Content manager indexes created successfully")
        except Exception as e:
            print(f"Error creating content indexes: {e}")
    
    async def setup_default_templates(self):
        """Setup default page and component templates"""
        try:
            default_templates = [
                {
                    "name": "Corporate Homepage",
                    "description": "Professional homepage template for corporate websites",
                    "category": "page",
                    "preview_image": "/images/templates/corporate-homepage.jpg",
                    "is_premium": False,
                    "components": [
                        {
                            "type": ComponentType.HERO_SECTION,
                            "title": "Hero Section",
                            "settings": {
                                "background_type": "image",
                                "overlay_opacity": 0.5,
                                "text_alignment": "center"
                            },
                            "content": {
                                "headline": "Empowering Rural Communities",
                                "subheadline": "Through ethical sourcing and sustainable practices",
                                "cta_text": "Learn More",
                                "cta_link": "#about",
                                "background_image": "/images/hero-bg.jpg"
                            },
                            "order": 1
                        },
                        {
                            "type": ComponentType.FEATURE_GRID,
                            "title": "Features Section",
                            "settings": {
                                "columns": 3,
                                "layout": "grid"
                            },
                            "content": {
                                "title": "Our Impact",
                                "features": [
                                    {
                                        "icon": "🌱",
                                        "title": "Sustainable Sourcing",
                                        "description": "Ethically sourced materials from local artisans"
                                    },
                                    {
                                        "icon": "🤝",
                                        "title": "Community Partnership",
                                        "description": "Direct partnerships with rural communities"
                                    },
                                    {
                                        "icon": "🎨",
                                        "title": "Authentic Crafts",
                                        "description": "Preserving traditional craftsmanship"
                                    }
                                ]
                            },
                            "order": 2
                        }
                    ]
                },
                {
                    "name": "E-commerce Product Page",
                    "description": "Product showcase template for D2C stores",
                    "category": "page",
                    "preview_image": "/images/templates/product-page.jpg",
                    "is_premium": False,
                    "components": [
                        {
                            "type": ComponentType.PRODUCT_SHOWCASE,
                            "title": "Product Display",
                            "settings": {
                                "image_position": "left",
                                "gallery_type": "thumbnails"
                            },
                            "order": 1
                        }
                    ]
                },
                {
                    "name": "Contact Section",
                    "description": "Professional contact form with information",
                    "category": "section",
                    "preview_image": "/images/templates/contact-section.jpg",
                    "is_premium": False,
                    "components": [
                        {
                            "type": ComponentType.CONTACT_FORM,
                            "title": "Contact Form",
                            "settings": {
                                "layout": "two_column",
                                "required_fields": ["name", "email", "message"]
                            },
                            "content": {
                                "title": "Get in Touch",
                                "subtitle": "We'd love to hear from you",
                                "success_message": "Thank you for your message!",
                                "button_text": "Send Message"
                            },
                            "order": 1
                        }
                    ]
                }
            ]
            
            for template_data in default_templates:
                template = Template(**template_data)
                await self.database.templates.update_one(
                    {"name": template.name},
                    {"$set": template.model_dump()},
                    upsert=True
                )
            
            print("Default templates setup completed")
        except Exception as e:
            print(f"Error setting up templates: {e}")
    
    async def setup_default_content(self):
        """Setup default content for existing websites"""
        try:
            # Get websites
            websites = await self.database.websites.find().to_list(None)
            
            for website in websites:
                website_id = website["id"]
                
                if website["type"] == "main_site":
                    # Create homepage for main site
                    homepage = Page(
                        website_id=website_id,
                        slug="homepage",
                        title="Homepage",
                        meta_description="Empowering rural communities through ethical sourcing and sustainable practices",
                        status="published",
                        components=[
                            ContentComponent(
                                type=ComponentType.HERO_SECTION,
                                title="Hero Section",
                                content={
                                    "headline": "Empowering Rural Communities",
                                    "subheadline": "Through ethical sourcing, sustainable practices, and meaningful partnerships that create lasting positive change.",
                                    "cta_text": "Explore Our Brands",
                                    "cta_link": "/store",
                                    "background_image": "/images/hero-rural-landscape.jpg"
                                },
                                styles={
                                    "background_color": "#10b981",
                                    "text_color": "#ffffff",
                                    "padding": "100px 0"
                                },
                                order=1
                            ),
                            ContentComponent(
                                type=ComponentType.FEATURE_GRID,
                                title="Our Impact",
                                content={
                                    "title": "Creating Meaningful Change",
                                    "subtitle": "Our approach to rural empowerment through ethical business practices",
                                    "features": [
                                        {
                                            "icon": "🌱",
                                            "title": "Sustainable Sourcing",
                                            "description": "We work directly with rural artisans and farmers, ensuring fair prices and sustainable practices that benefit both communities and the environment."
                                        },
                                        {
                                            "icon": "🤝",
                                            "title": "Community Partnerships",
                                            "description": "Building long-term relationships with rural communities, providing training, resources, and market access to help them thrive."
                                        },
                                        {
                                            "icon": "🎨",
                                            "title": "Preserving Heritage",
                                            "description": "Supporting traditional craftsmanship and cultural heritage while helping artisans reach global markets with their authentic creations."
                                        }
                                    ]
                                },
                                order=2
                            ),
                            ContentComponent(
                                type=ComponentType.CONTACT_FORM,
                                title="Contact Section",
                                content={
                                    "title": "Get in Touch",
                                    "subtitle": "Have questions about our mission or interested in partnering with us? We'd love to hear from you."
                                },
                                order=3
                            )
                        ],
                        created_by="system"
                    )
                    
                    await self.database.pages.update_one(
                        {"website_id": website_id, "slug": "homepage"},
                        {"$set": homepage.model_dump()},
                        upsert=True
                    )
                
                elif website["type"] == "d2c_store":
                    # Create store homepage
                    store_homepage = Page(
                        website_id=website_id,
                        slug="homepage",
                        title="Heritage Craft Co. - Authentic Artisan Products",
                        meta_description="Discover unique handcrafted treasures from skilled artisans worldwide. Ethically sourced, sustainably made.",
                        status="published",
                        components=[
                            ContentComponent(
                                type=ComponentType.HERO_SECTION,
                                title="Store Hero",
                                content={
                                    "headline": "Authentic Heritage Crafts",
                                    "subheadline": "Discover unique handcrafted treasures from skilled artisans worldwide. Each piece tells a story of tradition, craftsmanship, and cultural heritage.",
                                    "cta_text": "Shop Collection",
                                    "cta_link": "#products",
                                    "background_image": "/images/artisan-workshop.jpg"
                                },
                                order=1
                            ),
                            ContentComponent(
                                type=ComponentType.PRODUCT_SHOWCASE,
                                title="Featured Products",
                                content={
                                    "title": "Featured Collection",
                                    "subtitle": "Handpicked treasures from our artisan partners"
                                },
                                order=2
                            )
                        ],
                        created_by="system"
                    )
                    
                    await self.database.pages.update_one(
                        {"website_id": website_id, "slug": "homepage"},
                        {"$set": store_homepage.model_dump()},
                        upsert=True
                    )
            
            print("Default content setup completed")
        except Exception as e:
            print(f"Error setting up default content: {e}")
    
    async def upload_media_file(self, file: UploadFile, folder: str = "uploads", 
                               uploaded_by: str = None) -> MediaFile:
        """Upload and save media file"""
        try:
            # Validate file size
            if file.size > self.max_file_size:
                raise HTTPException(status_code=413, detail="File too large")
            
            # Generate unique filename
            file_extension = os.path.splitext(file.filename)[1]
            unique_filename = f"{uuid.uuid4()}{file_extension}"
            
            # Create folder path
            folder_path = os.path.join(self.upload_directory, folder)
            os.makedirs(folder_path, exist_ok=True)
            
            # Save file
            file_path = os.path.join(folder_path, unique_filename)
            with open(file_path, "wb") as buffer:
                content = await file.read()
                buffer.write(content)
            
            # Create media file record
            media_file = MediaFile(
                filename=unique_filename,
                original_filename=file.filename,
                file_type=self._get_file_type(file.content_type),
                mime_type=file.content_type,
                size=len(content),
                url=f"/uploads/{folder}/{unique_filename}",
                folder=folder,
                uploaded_by=uploaded_by
            )
            
            # Save to database
            await self.database.media_files.insert_one(media_file.model_dump())
            
            return media_file
            
        except Exception as e:
            print(f"Error uploading media file: {e}")
            raise HTTPException(status_code=500, detail="Failed to upload file")
    
    def _get_file_type(self, mime_type: str) -> str:
        """Determine file type from MIME type"""
        if mime_type.startswith("image/"):
            return "image"
        elif mime_type.startswith("video/"):
            return "video"
        else:
            return "document"
    
    async def get_page_by_slug(self, website_id: str, slug: str) -> Optional[Page]:
        """Get page by website ID and slug"""
        try:
            page_data = await self.database.pages.find_one({
                "website_id": website_id,
                "slug": slug
            })
            
            if page_data:
                page_data.pop('_id', None)
                return Page(**page_data)
            
            return None
        except Exception as e:
            print(f"Error getting page: {e}")
            return None
    
    async def update_page_content(self, page_id: str, components: List[ContentComponent], 
                                 updated_by: str = None) -> bool:
        """Update page content with new components"""
        try:
            # Update components
            components_data = [comp.model_dump() for comp in components]
            
            result = await self.database.pages.update_one(
                {"id": page_id},
                {
                    "$set": {
                        "components": components_data,
                        "updated_at": datetime.now(timezone.utc),
                        "updated_by": updated_by
                    }
                }
            )
            
            return result.modified_count > 0
        except Exception as e:
            print(f"Error updating page content: {e}")
            return False

# Global content manager service instance
content_manager_service = ContentManagerService()