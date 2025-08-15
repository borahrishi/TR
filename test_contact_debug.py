#!/usr/bin/env python3

import asyncio
import sys
import os
sys.path.append('/app/backend')

from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
import uuid
from datetime import datetime, timezone

# Load environment variables
load_dotenv('/app/backend/.env')

async def test_contact_form_logic():
    """Test the contact form logic without the FastAPI wrapper"""
    try:
        # Connect to database
        MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017")
        DATABASE_NAME = "truly_rural"
        
        client = AsyncIOMotorClient(MONGO_URL)
        database = client[DATABASE_NAME]
        
        # Test database connection
        await database.command("ping")
        print("✅ Database connection successful")
        
        # Test contact form data insertion
        contact_data = {
            "id": str(uuid.uuid4()),
            "name": "Debug Test User",
            "email": "debug@example.com",
            "subject": "Debug Test Subject",
            "message": "This is a debug test message",
            "status": "new",
            "website_id": "truly_rural",
            "created_at": datetime.now(timezone.utc)
        }
        
        # Insert contact data
        result = await database.contact_inquiries.insert_one(contact_data)
        print(f"✅ Contact inquiry inserted with ID: {contact_data['id']}")
        
        # Test email service imports
        try:
            from email_service import get_email_service, EmailDeliveryError
            from configuration_service import get_config_service
            print("✅ Email and configuration services imported successfully")
            
            # Initialize services
            email_service = get_email_service(database)
            config_service = get_config_service(database)
            
            # Test service initialization
            await email_service.initialize_default_templates("truly_rural")
            await config_service.initialize_default_configs("truly_rural")
            print("✅ Services initialized successfully")
            
            # Test configuration retrieval
            website_config = await config_service.get_merged_config("truly_rural")
            print(f"✅ Website config retrieved: {len(website_config)} categories")
            
            # Test email template retrieval
            template = await email_service.get_template("truly_rural", "contact_confirmation")
            if template:
                print("✅ Email template retrieved successfully")
            else:
                print("❌ Email template not found")
                
        except ImportError as e:
            print(f"❌ Import error: {e}")
        except Exception as e:
            print(f"❌ Service error: {e}")
            import traceback
            traceback.print_exc()
        
        # Close database connection
        client.close()
        
    except Exception as e:
        print(f"❌ Database error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_contact_form_logic())