"""
Configuration Service Module
Centralized configuration management for all website settings
"""

from fastapi import HTTPException
from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
import uuid

class WebsiteConfig(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    website_id: str
    category: str  # branding, email, payment, social, seo, analytics, etc.
    settings: Dict[str, Any] = {}
    is_active: bool = True
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class ConfigurationService:
    def __init__(self, database):
        self.database = database
        self.default_configs = {
            "truly_rural": {
                "branding": {
                    "company_name": "Truly Rural",
                    "tagline": "Empowering rural communities",
                    "primary_color": "#10b981",
                    "secondary_color": "#064e3b",
                    "logo_url": "",
                    "favicon_url": "",
                    "company_address": "Rural Empowerment Center, Main Street, Community Village"
                },
                "email": {
                    "sender_name": "Truly Rural Team",
                    "sender_email": "hello@trulyrural.com",
                    "reply_to": "support@trulyrural.com",
                    "contact_recipients": ["admin@trulyrural.com"],
                    "auto_respond": True,
                    "response_time": "24 hours"
                },
                "social": {
                    "facebook": "https://facebook.com/trulyrural",
                    "instagram": "https://instagram.com/trulyrural",
                    "twitter": "https://twitter.com/trulyrural",
                    "linkedin": "https://linkedin.com/company/trulyrural"
                },
                "analytics": {
                    "google_analytics": "",
                    "facebook_pixel": "",
                    "track_contact_forms": True,
                    "track_newsletter_signups": True
                },
                "seo": {
                    "meta_title": "Truly Rural - Empowering Rural Communities",
                    "meta_description": "Through ethical sourcing, sustainable practices, and meaningful partnerships that create lasting positive change in rural communities worldwide.",
                    "meta_keywords": "rural empowerment, ethical sourcing, sustainable practices, community development",
                    "og_image": ""
                }
            },
            "heritage_craft_store": {
                "branding": {
                    "store_name": "Heritage Craft Co.",
                    "tagline": "Authentic Heritage Crafts",
                    "primary_color": "#10b981",
                    "secondary_color": "#064e3b",
                    "currency": "USD",
                    "currency_symbol": "$",
                    "logo_url": "",
                    "favicon_url": "",
                    "company_address": "Heritage Craft Co., Artisan District, Craft City"
                },
                "email": {
                    "sender_name": "Heritage Craft Co.",
                    "sender_email": "orders@heritagecraft.co",
                    "reply_to": "support@heritagecraft.co",
                    "contact_recipients": ["sales@heritagecraft.co"],
                    "auto_respond": True,
                    "response_time": "24 hours"
                },
                "payment": {
                    "stripe_publishable_key": "",
                    "stripe_secret_key": "",
                    "paypal_client_id": "",
                    "accepted_currencies": ["USD", "EUR", "GBP"],
                    "tax_rate": 0.08,
                    "free_shipping_threshold": 100.0
                },
                "shipping": {
                    "domestic_rate": 5.99,
                    "international_rate": 15.99,
                    "express_rate": 12.99,
                    "free_threshold": 100.0,
                    "processing_time": "2-3 business days"
                },
                "inventory": {
                    "track_inventory": True,
                    "low_stock_threshold": 5,
                    "allow_backorders": False,
                    "notify_on_low_stock": True
                }
            }
        }
    
    async def initialize_default_configs(self, website_id: str):
        """Initialize default configurations for a website"""
        try:
            if website_id not in self.default_configs:
                print(f"No default config for website: {website_id}")
                return
            
            default_config = self.default_configs[website_id]
            
            for category, settings in default_config.items():
                existing = await self.database.website_configs.find_one({
                    "website_id": website_id,
                    "category": category
                })
                
                if not existing:
                    config = WebsiteConfig(
                        website_id=website_id,
                        category=category,
                        settings=settings
                    )
                    await self.database.website_configs.insert_one(config.model_dump())
            
            print(f"Default configurations initialized for: {website_id}")
        except Exception as e:
            print(f"Error initializing configs: {e}")
    
    async def get_config(self, website_id: str, category: str) -> Optional[Dict[str, Any]]:
        """Get configuration by website and category"""
        try:
            config = await self.database.website_configs.find_one({
                "website_id": website_id,
                "category": category,
                "is_active": True
            })
            
            if config:
                config.pop('_id', None)
                return config["settings"]
            return None
        except Exception as e:
            print(f"Error getting config: {e}")
            return None
    
    async def update_config(self, website_id: str, category: str, settings: Dict[str, Any]) -> bool:
        """Update configuration settings"""
        try:
            update_data = {
                "settings": settings,
                "updated_at": datetime.now(timezone.utc)
            }
            
            result = await self.database.website_configs.update_one(
                {"website_id": website_id, "category": category},
                {"$set": update_data},
                upsert=True
            )
            
            return result.modified_count > 0 or result.upserted_id is not None
        except Exception as e:
            print(f"Error updating config: {e}")
            return False
    
    async def get_all_configs(self, website_id: str) -> Dict[str, Any]:
        """Get all configurations for a website"""
        try:
            configs_cursor = self.database.website_configs.find({
                "website_id": website_id,
                "is_active": True
            })
            configs_list = await configs_cursor.to_list(length=None)
            
            result = {}
            for config in configs_list:
                result[config["category"]] = config["settings"]
            
            return result
        except Exception as e:
            print(f"Error getting all configs: {e}")
            return {}
    
    async def get_merged_config(self, website_id: str) -> Dict[str, Any]:
        """Get merged configuration with all categories"""
        try:
            all_configs = await self.get_all_configs(website_id)
            
            # Add computed values
            branding = all_configs.get("branding", {})
            email = all_configs.get("email", {})
            
            # Merge with runtime data
            merged = {
                **all_configs,
                "website_url": f"https://{website_id}.com",  # This would be dynamic in production
                "subscriber_count": await self._get_subscriber_count(website_id),
                "artisan_count": await self._get_artisan_count(website_id),
                "communities_helped": await self._get_communities_count(website_id)
            }
            
            return merged
        except Exception as e:
            print(f"Error getting merged config: {e}")
            return {}
    
    async def _get_subscriber_count(self, website_id: str) -> int:
        """Get subscriber count for website"""
        try:
            count = await self.database.newsletter.count_documents({
                "status": "active"
            })
            return count
        except:
            return 1000  # Default value
    
    async def _get_artisan_count(self, website_id: str) -> int:
        """Get artisan count"""
        try:
            # This would be from an artisans collection in production
            return 500
        except:
            return 500
    
    async def _get_communities_count(self, website_id: str) -> int:
        """Get communities helped count"""
        try:
            # This would be from a communities collection in production
            return 50
        except:
            return 50

# Global configuration service instance
config_service = None

def get_config_service(database):
    global config_service
    if config_service is None:
        config_service = ConfigurationService(database)
    return config_service