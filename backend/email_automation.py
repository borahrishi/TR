from fastapi import BackgroundTasks, HTTPException
from pydantic import BaseModel
from typing import Dict, List, Optional, Any
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timezone, timedelta
import asyncio
import uuid

class EmailService:
    def __init__(self, smtp_host: str = "smtp.gmail.com", smtp_port: int = 587):
        self.smtp_host = smtp_host
        self.smtp_port = smtp_port
        self.smtp_username = None
        self.smtp_password = None
        
    def configure(self, username: str, password: str):
        """Configure email service with credentials"""
        self.smtp_username = username
        self.smtp_password = password
    
    async def send_email(self, to_email: str, subject: str, html_content: str, from_name: str = "Heritage Craft Co."):
        """Send individual email"""
        if not self.smtp_username or not self.smtp_password:
            print("Email service not configured - email not sent")
            return False
            
        try:
            message = MIMEMultipart('alternative')
            message['Subject'] = subject
            message['From'] = f"{from_name} <{self.smtp_username}>"
            message['To'] = to_email
            
            html_part = MIMEText(html_content, 'html')
            message.attach(html_part)
            
            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_username, self.smtp_password)
                server.send_message(message)
                
            return True
        except Exception as e:
            print(f"Failed to send email: {e}")
            return False

# Global email service instance
email_service = EmailService()

# Email Templates
EMAIL_TEMPLATES = {
    "welcome": {
        "subject": "Welcome to Heritage Craft Co. - Your Journey Begins! 🎨",
        "html": """
        <div style="font-family: 'Arial', sans-serif; max-width: 600px; margin: 0 auto; background: #ffffff;">
            <div style="background: linear-gradient(135deg, #059669, #10b981); padding: 40px 20px; text-align: center;">
                <h1 style="color: #ffffff; font-size: 28px; margin: 0;">Welcome to Heritage Craft Co.</h1>
                <p style="color: #ffffff; font-size: 16px; margin: 10px 0 0;">Where Heritage Meets Luxury</p>
            </div>
            
            <div style="padding: 40px 20px;">
                <h2 style="color: #059669; font-size: 24px; margin-bottom: 20px;">Hello {{customer_name}}! 👋</h2>
                
                <p style="color: #374151; font-size: 16px; line-height: 1.6; margin-bottom: 20px;">
                    Thank you for joining our community of conscious shoppers who value authentic craftsmanship and ethical sourcing.
                </p>
                
                <div style="background: #f0fdf4; padding: 20px; border-radius: 8px; margin: 20px 0;">
                    <h3 style="color: #059669; font-size: 18px; margin-bottom: 15px;">🎁 Welcome Gift: 100 Loyalty Points!</h3>
                    <p style="color: #374151; font-size: 14px; margin: 0;">
                        We've added 100 loyalty points to your account. Use them towards your first purchase!
                    </p>
                </div>
                
                <div style="text-align: center; margin: 30px 0;">
                    <a href="{{store_url}}" style="background: #059669; color: #ffffff; padding: 15px 30px; text-decoration: none; border-radius: 8px; font-weight: bold; display: inline-block;">
                        Start Shopping
                    </a>
                </div>
                
                <h3 style="color: #374151; font-size: 18px; margin: 30px 0 15px;">What makes us special:</h3>
                <ul style="color: #374151; font-size: 14px; line-height: 1.6;">
                    <li>✨ Authentic handcrafted products from master artisans</li>
                    <li>🌍 Direct impact on rural communities worldwide</li>
                    <li>🎯 Fair trade and ethical sourcing guaranteed</li>
                    <li>🚚 Free global shipping on all orders</li>
                    <li>💎 Lifetime authenticity guarantee</li>
                </ul>
            </div>
            
            <div style="background: #f9fafb; padding: 20px; text-align: center; color: #6b7280; font-size: 12px;">
                <p>© 2024 Heritage Craft Co. | Empowering rural artisans worldwide</p>
            </div>
        </div>
        """
    },
    
    "abandoned_cart": {
        "subject": "Don't forget your handcrafted treasures! 🛒",
        "html": """
        <div style="font-family: 'Arial', sans-serif; max-width: 600px; margin: 0 auto; background: #ffffff;">
            <div style="background: linear-gradient(135deg, #f59e0b, #d97706); padding: 30px 20px; text-align: center;">
                <h1 style="color: #ffffff; font-size: 24px; margin: 0;">Your Cart is Waiting! 🛒</h1>
            </div>
            
            <div style="padding: 30px 20px;">
                <h2 style="color: #374151; font-size: 20px; margin-bottom: 20px;">Hi {{customer_name}},</h2>
                
                <p style="color: #374151; font-size: 16px; line-height: 1.6; margin-bottom: 20px;">
                    You left some beautiful handcrafted items in your cart. These authentic pieces are crafted by skilled artisans and waiting for you!
                </p>
                
                <div style="border: 1px solid #e5e7eb; border-radius: 8px; padding: 20px; margin: 20px 0;">
                    <h3 style="color: #374151; font-size: 18px; margin-bottom: 15px;">Items in your cart:</h3>
                    {{cart_items}}
                </div>
                
                <div style="background: #fef3c7; padding: 15px; border-radius: 8px; margin: 20px 0; text-align: center;">
                    <p style="color: #92400e; font-size: 14px; margin: 0; font-weight: bold;">
                        ⏰ Limited stock! Some items may sell out soon.
                    </p>
                </div>
                
                <div style="text-align: center; margin: 30px 0;">
                    <a href="{{checkout_url}}" style="background: #f59e0b; color: #ffffff; padding: 15px 30px; text-decoration: none; border-radius: 8px; font-weight: bold; display: inline-block;">
                        Complete Your Purchase
                    </a>
                </div>
                
                <p style="color: #6b7280; font-size: 14px; text-align: center;">
                    Need help? Reply to this email or contact our support team.
                </p>
            </div>
        </div>
        """
    },
    
    "order_confirmation": {
        "subject": "Order Confirmed! Your handcrafted treasures are on their way 📦",
        "html": """
        <div style="font-family: 'Arial', sans-serif; max-width: 600px; margin: 0 auto; background: #ffffff;">
            <div style="background: linear-gradient(135deg, #059669, #10b981); padding: 30px 20px; text-align: center;">
                <h1 style="color: #ffffff; font-size: 24px; margin: 0;">Order Confirmed! ✅</h1>
                <p style="color: #ffffff; font-size: 16px; margin: 10px 0 0;">Thank you for your purchase</p>
            </div>
            
            <div style="padding: 30px 20px;">
                <h2 style="color: #374151; font-size: 20px; margin-bottom: 20px;">Hi {{customer_name}},</h2>
                
                <p style="color: #374151; font-size: 16px; line-height: 1.6; margin-bottom: 20px;">
                    Your order has been confirmed and we're preparing your handcrafted items for shipment!
                </p>
                
                <div style="background: #f0fdf4; border: 1px solid #10b981; border-radius: 8px; padding: 20px; margin: 20px 0;">
                    <h3 style="color: #059669; font-size: 18px; margin-bottom: 10px;">Order Details</h3>
                    <p style="color: #374151; margin: 5px 0;"><strong>Order Number:</strong> {{order_number}}</p>
                    <p style="color: #374151; margin: 5px 0;"><strong>Order Date:</strong> {{order_date}}</p>
                    <p style="color: #374151; margin: 5px 0;"><strong>Total Amount:</strong> {{total_amount}}</p>
                </div>
                
                <div style="border: 1px solid #e5e7eb; border-radius: 8px; padding: 20px; margin: 20px 0;">
                    <h3 style="color: #374151; font-size: 18px; margin-bottom: 15px;">Order Items:</h3>
                    {{order_items}}
                </div>
                
                <div style="background: #fffbeb; border: 1px solid #f59e0b; border-radius: 8px; padding: 15px; margin: 20px 0;">
                    <h4 style="color: #92400e; font-size: 16px; margin-bottom: 10px;">🎁 Loyalty Points Earned!</h4>
                    <p style="color: #92400e; font-size: 14px; margin: 0;">
                        You've earned {{points_earned}} loyalty points with this purchase!
                    </p>
                </div>
                
                <div style="text-align: center; margin: 30px 0;">
                    <a href="{{tracking_url}}" style="background: #059669; color: #ffffff; padding: 12px 25px; text-decoration: none; border-radius: 8px; font-weight: bold; display: inline-block; margin-right: 10px;">
                        Track Order
                    </a>
                    <a href="{{account_url}}" style="background: #6b7280; color: #ffffff; padding: 12px 25px; text-decoration: none; border-radius: 8px; font-weight: bold; display: inline-block;">
                        View Account
                    </a>
                </div>
            </div>
        </div>
        """
    },
    
    "shipping_notification": {
        "subject": "Your order is on its way! 🚚 Tracking: {{tracking_number}}",
        "html": """
        <div style="font-family: 'Arial', sans-serif; max-width: 600px; margin: 0 auto; background: #ffffff;">
            <div style="background: linear-gradient(135deg, #3b82f6, #1d4ed8); padding: 30px 20px; text-align: center;">
                <h1 style="color: #ffffff; font-size: 24px; margin: 0;">Your Order Has Shipped! 🚚</h1>
            </div>
            
            <div style="padding: 30px 20px;">
                <h2 style="color: #374151; font-size: 20px; margin-bottom: 20px;">Hi {{customer_name}},</h2>
                
                <p style="color: #374151; font-size: 16px; line-height: 1.6; margin-bottom: 20px;">
                    Great news! Your handcrafted treasures are now on their way to you.
                </p>
                
                <div style="background: #dbeafe; border: 1px solid #3b82f6; border-radius: 8px; padding: 20px; margin: 20px 0; text-align: center;">
                    <h3 style="color: #1d4ed8; font-size: 18px; margin-bottom: 10px;">Tracking Information</h3>
                    <p style="color: #374151; margin: 5px 0;"><strong>Tracking Number:</strong> {{tracking_number}}</p>
                    <p style="color: #374151; margin: 5px 0;"><strong>Carrier:</strong> {{carrier}}</p>
                    <p style="color: #374151; margin: 5px 0;"><strong>Estimated Delivery:</strong> {{estimated_delivery}}</p>
                </div>
                
                <div style="text-align: center; margin: 30px 0;">
                    <a href="{{tracking_url}}" style="background: #3b82f6; color: #ffffff; padding: 15px 30px; text-decoration: none; border-radius: 8px; font-weight: bold; display: inline-block;">
                        Track Your Package
                    </a>
                </div>
                
                <div style="background: #f9fafb; border-radius: 8px; padding: 20px; margin: 20px 0;">
                    <h4 style="color: #374151; font-size: 16px; margin-bottom: 10px;">What happens next?</h4>
                    <ul style="color: #374151; font-size: 14px; line-height: 1.6; margin: 0; padding-left: 20px;">
                        <li>You'll receive tracking updates via email</li>
                        <li>Package will be delivered to your address</li>
                        <li>No signature required for most deliveries</li>
                        <li>Contact us if you have any questions</li>
                    </ul>
                </div>
            </div>
        </div>
        """
    }
}

class EmailAutomation:
    def __init__(self, database):
        self.db = database
        
    async def send_welcome_email(self, user_email: str, user_name: str):
        """Send welcome email to new users"""
        template = EMAIL_TEMPLATES["welcome"]
        html_content = template["html"].replace("{{customer_name}}", user_name)
        html_content = html_content.replace("{{store_url}}", "https://heritageraftco.com/store")
        
        return await email_service.send_email(
            to_email=user_email,
            subject=template["subject"],
            html_content=html_content
        )
    
    async def send_abandoned_cart_email(self, user_email: str, user_name: str, cart_items: List[Dict]):
        """Send abandoned cart recovery email"""
        template = EMAIL_TEMPLATES["abandoned_cart"]
        
        # Format cart items
        items_html = ""
        for item in cart_items:
            items_html += f"""
            <div style="display: flex; padding: 10px 0; border-bottom: 1px solid #e5e7eb;">
                <div style="flex: 1;">
                    <h4 style="margin: 0; color: #374151;">{item['name']}</h4>
                    <p style="margin: 5px 0; color: #6b7280; font-size: 14px;">Qty: {item['quantity']}</p>
                </div>
                <div style="text-align: right;">
                    <p style="margin: 0; font-weight: bold; color: #059669;">${item['price']}</p>
                </div>
            </div>
            """
        
        html_content = template["html"].replace("{{customer_name}}", user_name)
        html_content = html_content.replace("{{cart_items}}", items_html)
        html_content = html_content.replace("{{checkout_url}}", "https://heritageraftco.com/checkout")
        
        return await email_service.send_email(
            to_email=user_email,
            subject=template["subject"],
            html_content=html_content
        )
    
    async def send_order_confirmation(self, order_data: Dict):
        """Send order confirmation email"""
        template = EMAIL_TEMPLATES["order_confirmation"]
        
        # Format order items
        items_html = ""
        for item in order_data['items']:
            items_html += f"""
            <div style="display: flex; padding: 10px 0; border-bottom: 1px solid #e5e7eb;">
                <div style="flex: 1;">
                    <h4 style="margin: 0; color: #374151;">{item['name']}</h4>
                    <p style="margin: 5px 0; color: #6b7280; font-size: 14px;">Qty: {item['quantity']} | By: {item.get('artisan', 'Artisan')}</p>
                </div>
                <div style="text-align: right;">
                    <p style="margin: 0; font-weight: bold; color: #059669;">${item['price'] * item['quantity']}</p>
                </div>
            </div>
            """
        
        html_content = template["html"].replace("{{customer_name}}", order_data['customer_name'])
        html_content = html_content.replace("{{order_number}}", order_data['id'])
        html_content = html_content.replace("{{order_date}}", order_data['created_at'])
        html_content = html_content.replace("{{total_amount}}", f"${order_data['total_amount']}")
        html_content = html_content.replace("{{order_items}}", items_html)
        html_content = html_content.replace("{{points_earned}}", str(order_data.get('points_earned', 0)))
        html_content = html_content.replace("{{tracking_url}}", f"https://heritageraftco.com/track/{order_data['id']}")
        html_content = html_content.replace("{{account_url}}", "https://heritageraftco.com/account")
        
        return await email_service.send_email(
            to_email=order_data['customer_email'],
            subject=template["subject"],
            html_content=html_content
        )
    
    async def send_shipping_notification(self, order_data: Dict, tracking_info: Dict):
        """Send shipping notification email"""
        template = EMAIL_TEMPLATES["shipping_notification"]
        
        html_content = template["html"].replace("{{customer_name}}", order_data['customer_name'])
        html_content = html_content.replace("{{tracking_number}}", tracking_info['tracking_number'])
        html_content = html_content.replace("{{carrier}}", tracking_info['carrier'])
        html_content = html_content.replace("{{estimated_delivery}}", tracking_info['estimated_delivery'])
        html_content = html_content.replace("{{tracking_url}}", tracking_info['tracking_url'])
        
        subject = template["subject"].replace("{{tracking_number}}", tracking_info['tracking_number'])
        
        return await email_service.send_email(
            to_email=order_data['customer_email'],
            subject=subject,
            html_content=html_content
        )
    
    async def schedule_abandoned_cart_recovery(self, user_id: str, cart_data: Dict):
        """Schedule abandoned cart email series"""
        # In production, use a job queue like Celery or RQ
        # For now, we'll use a simple delay
        await asyncio.sleep(3600)  # Wait 1 hour
        
        # Check if cart is still abandoned
        user = await self.db.users.find_one({"id": user_id})
        if user and cart_data:  # Logic to check if cart is still abandoned
            await self.send_abandoned_cart_email(
                user_email=user['email'],
                user_name=user['name'],
                cart_items=cart_data['items']
            )

# Background task functions
async def trigger_welcome_email(email: str, name: str):
    """Background task to send welcome email"""
    automation = EmailAutomation(None)
    await automation.send_welcome_email(email, name)

async def trigger_order_confirmation(order_data: dict):
    """Background task to send order confirmation"""
    automation = EmailAutomation(None)
    await automation.send_order_confirmation(order_data)

async def trigger_abandoned_cart_recovery(user_id: str, cart_data: dict):
    """Background task for abandoned cart recovery"""
    automation = EmailAutomation(None)
    await automation.schedule_abandoned_cart_recovery(user_id, cart_data)