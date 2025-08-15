"""
Email Service Module
Handles all email sending with admin-configurable settings
"""

from fastapi import HTTPException
from pydantic import BaseModel, EmailStr, Field
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
import uuid
import os
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail, To
import asyncio
from jinja2 import Template

class EmailConfig(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    website_id: str
    provider: str = "sendgrid"  # sendgrid, smtp, etc.
    api_key: Optional[str] = None
    sender_email: str
    sender_name: str
    reply_to: Optional[str] = None
    is_active: bool = True
    templates: Dict[str, Any] = {}
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class EmailTemplate(BaseModel):
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    type: str  # contact_confirmation, newsletter_welcome, etc.
    subject: str
    html_content: str
    text_content: Optional[str] = None
    variables: List[str] = []  # List of variables used in template
    website_id: str
    is_active: bool = True
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

class EmailDeliveryError(Exception):
    pass

class EmailService:
    def __init__(self, database):
        self.database = database
        self.default_templates = {
            "contact_confirmation": {
                "subject": "Thank you for contacting {{ company_name }}",
                "html_content": """
                <html>
                <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
                    <div style="background: linear-gradient(135deg, #10b981, #064e3b); padding: 30px; text-align: center;">
                        <h1 style="color: white; margin: 0;">{{ company_name }}</h1>
                    </div>
                    
                    <div style="padding: 30px;">
                        <h2 style="color: #1f2937;">Thank you for reaching out!</h2>
                        
                        <p>Dear {{ customer_name }},</p>
                        
                        <p>We have received your inquiry about <strong>{{ subject }}</strong> and truly appreciate you taking the time to contact us.</p>
                        
                        <div style="background: #f3f4f6; padding: 20px; border-radius: 8px; margin: 20px 0;">
                            <h3 style="margin-top: 0; color: #374151;">Your Message:</h3>
                            <p style="margin-bottom: 0; font-style: italic;">"{{ message }}"</p>
                        </div>
                        
                        <p>Our team will review your message and respond within <strong>24 hours</strong>. If your inquiry is urgent, please don't hesitate to call us directly.</p>
                        
                        <div style="background: #dcfce7; padding: 15px; border-radius: 8px; border-left: 4px solid #10b981;">
                            <p style="margin: 0; color: #166534;"><strong>What happens next?</strong></p>
                            <ul style="color: #166534; margin: 10px 0 0 0;">
                                <li>We'll assign your inquiry to the right team member</li>
                                <li>You'll receive a detailed response within 24 hours</li>
                                <li>If needed, we'll schedule a follow-up conversation</li>
                            </ul>
                        </div>
                        
                        <p>In the meantime, you might be interested in:</p>
                        <ul>
                            <li><a href="{{ website_url }}/about" style="color: #10b981;">Learning more about our mission</a></li>
                            <li><a href="{{ website_url }}/store" style="color: #10b981;">Exploring our latest collections</a></li>
                            <li><a href="{{ website_url }}/impact" style="color: #10b981;">Seeing our community impact</a></li>
                        </ul>
                        
                        <p>Thank you for being part of our journey to empower rural communities!</p>
                        
                        <p>Warm regards,<br>
                        <strong>The {{ company_name }} Team</strong></p>
                    </div>
                    
                    <div style="background: #f9fafb; padding: 20px; text-align: center; color: #6b7280; font-size: 14px;">
                        <p>{{ company_name }} | {{ company_address }}</p>
                        <p>This email was sent because you contacted us through our website.</p>
                    </div>
                </body>
                </html>
                """,
                "variables": ["company_name", "customer_name", "subject", "message", "website_url", "company_address"]
            },
            "newsletter_welcome": {
                "subject": "Welcome to {{ company_name }} - Your Journey Begins!",
                "html_content": """
                <html>
                <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
                    <div style="background: linear-gradient(135deg, #10b981, #064e3b); padding: 30px; text-align: center;">
                        <h1 style="color: white; margin: 0;">Welcome to {{ company_name }}!</h1>
                        <p style="color: #d1fae5; margin: 10px 0 0 0;">Thank you for joining our community</p>
                    </div>
                    
                    <div style="padding: 30px;">
                        <h2 style="color: #1f2937;">Hello, {{ customer_name }}! 👋</h2>
                        
                        <p>We're thrilled to welcome you to the {{ company_name }} family! By subscribing to our newsletter, you've joined a community of {{ subscriber_count }}+ people who believe in empowering rural communities and supporting traditional craftsmanship.</p>
                        
                        <div style="background: #dcfce7; padding: 20px; border-radius: 8px; margin: 20px 0;">
                            <h3 style="margin-top: 0; color: #166534;">What to expect from us:</h3>
                            <ul style="color: #166534; margin: 0;">
                                <li><strong>Artisan stories</strong> - Meet the craftspeople behind our products</li>
                                <li><strong>New arrivals</strong> - Be first to see our latest collections</li>
                                <li><strong>Impact updates</strong> - See how your support changes lives</li>
                                <li><strong>Exclusive offers</strong> - Special discounts just for subscribers</li>
                                <li><strong>Behind-the-scenes</strong> - Inside look at our mission</li>
                            </ul>
                        </div>
                        
                        <div style="text-align: center; margin: 30px 0;">
                            <a href="{{ website_url }}/store" style="background: #10b981; color: white; padding: 15px 30px; text-decoration: none; border-radius: 8px; font-weight: bold; display: inline-block;">Explore Our Collections</a>
                        </div>
                        
                        <h3 style="color: #374151;">Start your journey:</h3>
                        <div style="display: flex; gap: 15px; margin: 20px 0;">
                            <div style="flex: 1; background: #f3f4f6; padding: 15px; border-radius: 8px; text-align: center;">
                                <h4 style="margin: 0 0 10px 0; color: #10b981;">🎨 Discover Artisans</h4>
                                <p style="margin: 0; font-size: 14px;">Meet the talented craftspeople from {{ artisan_count }}+ communities</p>
                            </div>
                            <div style="flex: 1; background: #f3f4f6; padding: 15px; border-radius: 8px; text-align: center;">
                                <h4 style="margin: 0 0 10px 0; color: #10b981;">🌍 Track Impact</h4>
                                <p style="margin: 0; font-size: 14px;">See how we've supported {{ communities_helped }}+ rural communities</p>
                            </div>
                        </div>
                        
                        <p>P.S. Follow us on social media for daily inspiration and updates!</p>
                        
                        <div style="text-align: center; margin: 20px 0;">
                            <a href="{{ social_facebook }}" style="margin: 0 10px; color: #10b981;">Facebook</a>
                            <a href="{{ social_instagram }}" style="margin: 0 10px; color: #10b981;">Instagram</a>
                            <a href="{{ social_twitter }}" style="margin: 0 10px; color: #10b981;">Twitter</a>
                        </div>
                        
                        <p>Welcome aboard!<br>
                        <strong>The {{ company_name }} Team</strong></p>
                    </div>
                    
                    <div style="background: #f9fafb; padding: 20px; text-align: center; color: #6b7280; font-size: 14px;">
                        <p>{{ company_name }} | {{ company_address }}</p>
                        <p>You're receiving this because you subscribed to our newsletter.</p>
                        <p><a href="{{ unsubscribe_url }}" style="color: #6b7280;">Unsubscribe</a> | <a href="{{ preferences_url }}" style="color: #6b7280;">Update Preferences</a></p>
                    </div>
                </body>
                </html>
                """,
                "variables": ["company_name", "customer_name", "subscriber_count", "website_url", "artisan_count", "communities_helped", "social_facebook", "social_instagram", "social_twitter", "company_address", "unsubscribe_url", "preferences_url"]
            },
            "contact_internal_notification": {
                "subject": "New Contact Inquiry: {{ subject }}",
                "html_content": """
                <html>
                <body style="font-family: monospace; max-width: 600px; margin: 0 auto;">
                    <div style="background: #fee2e2; padding: 20px; border-left: 4px solid #dc2626;">
                        <h2 style="color: #dc2626; margin: 0;">🚨 New Contact Inquiry</h2>
                        <p style="margin: 5px 0 0 0; color: #7f1d1d;">{{ company_name }} - {{ website_id }}</p>
                    </div>
                    
                    <div style="padding: 20px; background: #f9fafb;">
                        <table style="width: 100%; border-collapse: collapse;">
                            <tr>
                                <td style="padding: 8px; font-weight: bold; border-bottom: 1px solid #e5e7eb;">From:</td>
                                <td style="padding: 8px; border-bottom: 1px solid #e5e7eb;">{{ customer_name }} &lt;{{ customer_email }}&gt;</td>
                            </tr>
                            <tr>
                                <td style="padding: 8px; font-weight: bold; border-bottom: 1px solid #e5e7eb;">Subject:</td>
                                <td style="padding: 8px; border-bottom: 1px solid #e5e7eb;">{{ subject }}</td>
                            </tr>
                            <tr>
                                <td style="padding: 8px; font-weight: bold; border-bottom: 1px solid #e5e7eb;">Received:</td>
                                <td style="padding: 8px; border-bottom: 1px solid #e5e7eb;">{{ received_at }}</td>
                            </tr>
                            <tr>
                                <td style="padding: 8px; font-weight: bold; border-bottom: 1px solid #e5e7eb;">Website:</td>
                                <td style="padding: 8px; border-bottom: 1px solid #e5e7eb;"><a href="{{ website_url }}">{{ website_url }}</a></td>
                            </tr>
                        </table>
                    </div>
                    
                    <div style="padding: 20px;">
                        <h3 style="color: #374151; margin: 0 0 10px 0;">Message:</h3>
                        <div style="background: white; padding: 15px; border: 1px solid #e5e7eb; border-radius: 4px;">
                            <p style="margin: 0; white-space: pre-wrap;">{{ message }}</p>
                        </div>
                    </div>
                    
                    <div style="background: #ddd6fe; padding: 15px; text-align: center;">
                        <a href="mailto:{{ customer_email }}?subject={{ reply_subject }}" style="background: #7c3aed; color: white; padding: 10px 20px; text-decoration: none; border-radius: 4px; font-weight: bold;">Reply to {{ customer_name }}</a>
                    </div>
                    
                    <div style="padding: 15px; color: #6b7280; font-size: 12px; text-align: center;">
                        <p>Inquiry ID: {{ inquiry_id }} | Auto-generated by {{ company_name }} Contact System</p>
                    </div>
                </body>
                </html>
                """,
                "variables": ["company_name", "website_id", "customer_name", "customer_email", "subject", "message", "received_at", "website_url", "reply_subject", "inquiry_id"]
            }
        }
    
    async def initialize_default_templates(self, website_id: str):
        """Initialize default email templates for a website"""
        try:
            existing = await self.database.email_templates.find_one({
                "website_id": website_id,
                "type": "contact_confirmation"
            })
            
            if not existing:
                templates = []
                for template_type, template_data in self.default_templates.items():
                    template = EmailTemplate(
                        name=template_type.replace("_", " ").title(),
                        type=template_type,
                        subject=template_data["subject"],
                        html_content=template_data["html_content"],
                        variables=template_data["variables"],
                        website_id=website_id
                    )
                    templates.append(template.model_dump())
                
                await self.database.email_templates.insert_many(templates)
                print(f"Default email templates initialized for website: {website_id}")
        except Exception as e:
            print(f"Error initializing email templates: {e}")
    
    async def get_email_config(self, website_id: str) -> Optional[EmailConfig]:
        """Get email configuration for a website"""
        try:
            config = await self.database.email_configs.find_one({"website_id": website_id})
            if config:
                config.pop('_id', None)
                return EmailConfig(**config)
            return None
        except Exception as e:
            print(f"Error getting email config: {e}")
            return None
    
    async def save_email_config(self, config: EmailConfig) -> bool:
        """Save email configuration"""
        try:
            config.updated_at = datetime.now(timezone.utc)
            await self.database.email_configs.update_one(
                {"website_id": config.website_id},
                {"$set": config.model_dump()},
                upsert=True
            )
            return True
        except Exception as e:
            print(f"Error saving email config: {e}")
            return False
    
    async def get_template(self, website_id: str, template_type: str) -> Optional[EmailTemplate]:
        """Get email template by type"""
        try:
            template = await self.database.email_templates.find_one({
                "website_id": website_id,
                "type": template_type,
                "is_active": True
            })
            if template:
                template.pop('_id', None)
                return EmailTemplate(**template)
            return None
        except Exception as e:
            print(f"Error getting email template: {e}")
            return None
    
    def render_template(self, template: EmailTemplate, variables: Dict[str, Any]) -> Dict[str, str]:
        """Render email template with variables"""
        try:
            subject_template = Template(template.subject)
            html_template = Template(template.html_content)
            
            rendered_subject = subject_template.render(**variables)
            rendered_html = html_template.render(**variables)
            
            return {
                "subject": rendered_subject,
                "html_content": rendered_html,
                "text_content": template.text_content or ""
            }
        except Exception as e:
            print(f"Error rendering template: {e}")
            return {
                "subject": "Error rendering subject",
                "html_content": "Error rendering email content",
                "text_content": ""
            }
    
    async def send_email(
        self,
        website_id: str,
        to_email: str,
        template_type: str,
        variables: Dict[str, Any],
        to_name: Optional[str] = None
    ) -> bool:
        """Send email using configured settings and template"""
        try:
            # Get email configuration
            config = await self.get_email_config(website_id)
            if not config or not config.is_active:
                raise EmailDeliveryError(f"Email not configured for website: {website_id}")
            
            # Get email template
            template = await self.get_template(website_id, template_type)
            if not template:
                raise EmailDeliveryError(f"Template not found: {template_type}")
            
            # Render template
            rendered = self.render_template(template, variables)
            
            # Send email based on provider
            if config.provider == "sendgrid":
                return await self._send_sendgrid_email(
                    config=config,
                    to_email=to_email,
                    to_name=to_name,
                    subject=rendered["subject"],
                    html_content=rendered["html_content"]
                )
            else:
                raise EmailDeliveryError(f"Unsupported email provider: {config.provider}")
                
        except Exception as e:
            print(f"Error sending email: {e}")
            raise EmailDeliveryError(str(e))
    
    async def _send_sendgrid_email(
        self,
        config: EmailConfig,
        to_email: str,
        subject: str,
        html_content: str,
        to_name: Optional[str] = None
    ) -> bool:
        """Send email via SendGrid"""
        try:
            # Use API key from config or environment
            api_key = config.api_key or os.getenv("SENDGRID_API_KEY")
            if not api_key:
                raise EmailDeliveryError("SendGrid API key not configured")
            
            sg = SendGridAPIClient(api_key)
            
            # Create email
            to_list = [To(email=to_email, name=to_name)] if to_name else [to_email]
            
            message = Mail(
                from_email=(config.sender_email, config.sender_name),
                to_emails=to_list,
                subject=subject,
                html_content=html_content
            )
            
            if config.reply_to:
                message.reply_to = config.reply_to
            
            # Send email
            response = sg.send(message)
            
            # Log email sent
            await self._log_email_sent(
                website_id=config.website_id,
                to_email=to_email,
                subject=subject,
                status="sent" if response.status_code == 202 else "failed"
            )
            
            return response.status_code == 202
            
        except Exception as e:
            await self._log_email_sent(
                website_id=config.website_id,
                to_email=to_email,
                subject=subject,
                status="error",
                error_message=str(e)
            )
            raise EmailDeliveryError(f"SendGrid error: {str(e)}")
    
    async def _log_email_sent(
        self,
        website_id: str,
        to_email: str,
        subject: str,
        status: str,
        error_message: Optional[str] = None
    ):
        """Log email sending attempt"""
        try:
            log_entry = {
                "id": str(uuid.uuid4()),
                "website_id": website_id,
                "to_email": to_email,
                "subject": subject,
                "status": status,
                "error_message": error_message,
                "sent_at": datetime.now(timezone.utc)
            }
            await self.database.email_logs.insert_one(log_entry)
        except Exception as e:
            print(f"Error logging email: {e}")

# Global email service instance
email_service = None

def get_email_service(database):
    global email_service
    if email_service is None:
        email_service = EmailService(database)
    return email_service