"""
Production-ready API Documentation Configuration
Auto-generates comprehensive API documentation using FastAPI's OpenAPI features
"""

from fastapi import FastAPI
from fastapi.openapi.docs import get_swagger_ui_html, get_redoc_html
from fastapi.openapi.utils import get_openapi
from typing import Dict, Any

def configure_api_documentation(app: FastAPI) -> None:
    """Configure comprehensive API documentation"""
    
    # Custom OpenAPI schema
    def custom_openapi():
        if app.openapi_schema:
            return app.openapi_schema
            
        openapi_schema = get_openapi(
            title="Truly Rural D2C Platform API",
            version="1.0.0",
            description="""
            ## 🌾 Truly Rural D2C Platform API

            A comprehensive e-commerce API for connecting traditional artisans with global markets through ethical sourcing and sustainable practices.

            ### 🚀 Features
            - **E-commerce**: Complete product catalog, cart, and checkout functionality
            - **Payment Processing**: Secure Stripe integration with multiple packages
            - **User Management**: Authentication, profiles, and loyalty system
            - **Analytics**: Comprehensive event tracking and business metrics
            - **Admin Portal**: Complete management interface for all platform aspects
            - **Contact System**: Contact forms and newsletter management

            ### 🔐 Authentication
            Most endpoints require authentication. Use the `/api/auth/login` endpoint to obtain access tokens.

            ### 📊 Analytics
            All user interactions are automatically tracked for analytics and business insights.

            ### 🛡️ Rate Limiting
            API requests are rate-limited to ensure fair usage and system stability.

            ### 📞 Support
            For API support, contact: hello@trulyrural.com
            """,
            routes=app.routes,
            servers=[
                {
                    "url": "https://your-production-domain.com",
                    "description": "Production server"
                },
                {
                    "url": "http://localhost:8001",
                    "description": "Development server"
                }
            ]
        )
        
        # Add additional metadata
        openapi_schema["info"]["contact"] = {
            "name": "Truly Rural API Support",
            "email": "hello@trulyrural.com",
            "url": "https://trulyrural.com/contact"
        }
        
        openapi_schema["info"]["license"] = {
            "name": "Proprietary",
            "url": "https://trulyrural.com/license"
        }
        
        # Add security schemes
        openapi_schema["components"]["securitySchemes"] = {
            "BearerAuth": {
                "type": "http",
                "scheme": "bearer",
                "bearerFormat": "JWT"
            },
            "ApiKeyAuth": {
                "type": "apiKey",
                "in": "header",
                "name": "X-API-Key"
            }
        }
        
        # Add common responses
        openapi_schema["components"]["responses"] = {
            "UnauthorizedError": {
                "description": "Authentication information is missing or invalid",
                "content": {
                    "application/json": {
                        "schema": {
                            "type": "object",
                            "properties": {
                                "detail": {"type": "string", "example": "Not authenticated"}
                            }
                        }
                    }
                }
            },
            "ValidationError": {
                "description": "Request validation error",
                "content": {
                    "application/json": {
                        "schema": {
                            "type": "object",
                            "properties": {
                                "detail": {
                                    "type": "array",
                                    "items": {
                                        "type": "object",
                                        "properties": {
                                            "loc": {"type": "array"},
                                            "msg": {"type": "string"},
                                            "type": {"type": "string"}
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            },
            "RateLimitError": {
                "description": "Rate limit exceeded",
                "content": {
                    "application/json": {
                        "schema": {
                            "type": "object",
                            "properties": {
                                "detail": {"type": "string", "example": "Rate limit exceeded"}
                            }
                        }
                    }
                }
            }
        }
        
        # Tag groups for better organization
        openapi_schema["tags"] = [
            {
                "name": "Health",
                "description": "System health and status endpoints"
            },
            {
                "name": "Authentication",
                "description": "User authentication and authorization"
            },
            {
                "name": "Products",
                "description": "Product catalog management"
            },
            {
                "name": "Orders",
                "description": "Order processing and management"
            },
            {
                "name": "Payments",
                "description": "Payment processing with Stripe integration"
            },
            {
                "name": "Users",
                "description": "User management and profiles"
            },
            {
                "name": "Contact",
                "description": "Contact forms and newsletter management"
            },
            {
                "name": "Analytics",
                "description": "Analytics and metrics endpoints"
            },
            {
                "name": "Admin",
                "description": "Administrative functions (requires admin role)"
            },
            {
                "name": "Company",
                "description": "Company information and content management"
            }
        ]
        
        app.openapi_schema = openapi_schema
        return app.openapi_schema

    app.openapi = custom_openapi

# Endpoint documentation helpers
def add_endpoint_docs(
    summary: str,
    description: str,
    tags: list = None,
    responses: Dict[int, Dict[str, Any]] = None
):
    """Decorator to add comprehensive documentation to endpoints"""
    def decorator(func):
        if tags:
            func.__doc__ = f"""
            {description}
            
            **Tags:** {', '.join(tags)}
            """
        else:
            func.__doc__ = description
            
        # Add to function metadata for FastAPI
        if not hasattr(func, '__annotations__'):
            func.__annotations__ = {}
            
        func.__dict__['summary'] = summary
        func.__dict__['description'] = description
        func.__dict__['tags'] = tags or []
        func.__dict__['responses'] = responses or {}
        
        return func
    return decorator

# Common response schemas
COMMON_RESPONSES = {
    400: {
        "description": "Bad Request",
        "content": {
            "application/json": {
                "schema": {
                    "type": "object",
                    "properties": {
                        "detail": {"type": "string"}
                    }
                }
            }
        }
    },
    401: {"$ref": "#/components/responses/UnauthorizedError"},
    422: {"$ref": "#/components/responses/ValidationError"},
    429: {"$ref": "#/components/responses/RateLimitError"},
    500: {
        "description": "Internal Server Error",
        "content": {
            "application/json": {
                "schema": {
                    "type": "object",
                    "properties": {
                        "detail": {"type": "string", "example": "Internal server error"}
                    }
                }
            }
        }
    }
}

# API Examples for documentation
API_EXAMPLES = {
    "contact_form": {
        "summary": "Submit contact form",
        "value": {
            "name": "John Smith",
            "email": "john@example.com",
            "subject": "Partnership Inquiry",
            "message": "I'm interested in partnering with Truly Rural to showcase artisans from my region."
        }
    },
    "newsletter_subscription": {
        "summary": "Subscribe to newsletter",
        "value": {
            "email": "subscriber@example.com"
        }
    },
    "payment_checkout": {
        "summary": "Create payment checkout session",
        "value": {
            "package_id": "premium",
            "origin_url": "https://your-domain.com",
            "customer_email": "customer@example.com",
            "metadata": {
                "source": "web_store",
                "campaign": "summer_sale"
            }
        }
    },
    "user_registration": {
        "summary": "User registration",
        "value": {
            "name": "Jane Doe",
            "email": "jane@example.com",
            "password": "SecurePassword123!"
        }
    }
}