# models/schemas.py
from pydantic import BaseModel, validator
from typing import List, Optional, Dict, Any
from datetime import datetime

class StoreAnalysisRequest(BaseModel):
    """Request model for store analysis - matches frontend API call"""
    store_url: str
    force_refresh: Optional[bool] = False
    
    @validator('store_url')
    def validate_url(cls, v):
        """Validate and clean the store URL"""
        if not v:
            raise ValueError('Store URL is required')
        
        # Remove common prefixes if present
        v = v.strip()
        if v.startswith('http://'):
            v = v[7:]
        elif v.startswith('https://'):
            v = v[8:]
        
        # Remove www. if present
        if v.startswith('www.'):
            v = v[4:]
            
        # Ensure it's a valid format
        if not v or '.' not in v:
            raise ValueError('Invalid URL format')
            
        return v

# EXACT MATCH for frontend TypeScript interfaces
class Product(BaseModel):
    """Exact match for frontend Product interface"""
    id: str
    name: str
    price: str
    compareAtPrice: Optional[str] = None  # Frontend uses compareAtPrice, not original_price
    image: str
    category: str
    inStock: bool
    description: str


class HeroProduct(BaseModel):
    """Exact match for frontend HeroProduct interface"""
    id: str
    name: str
    price: str
    image: str
    position: int

class StorePolicy(BaseModel):
    """Exact match for frontend StorePolicy interface"""
    id: str
    name: str
    content: str
    lastUpdated: str

class FAQ(BaseModel):
    """Exact match for frontend FAQ interface"""
    id: str
    question: str
    answer: str
    category: str

class SocialMedia(BaseModel):
    """Exact match for frontend SocialMedia interface"""
    platform: str
    handle: str
    url: str
    verified: bool
    followerCount: Optional[int] = None

class ContactInfo(BaseModel):
    """Exact match for frontend ContactInfo interface"""
    type: str  # 'email' | 'phone' | 'address'
    value: str
    label: str
    primary: bool

class BrandInfo(BaseModel):
    """Exact match for frontend BrandInfo interface"""
    about: str
    description: str
    founded: Optional[str] = None
    headquarters: Optional[str] = None
    mission: Optional[str] = None

class ImportantLink(BaseModel):
    """Exact match for frontend ImportantLink interface"""
    id: str
    name: str
    url: str
    category: str
    description: str

class ShopifyInsights(BaseModel):
    """EXACT MATCH for frontend ShopifyInsights interface"""
    storeUrl: str
    storeName: str
    lastAnalyzed: str
    products: List[Product]
    heroProducts: List[HeroProduct]
    policies: List[StorePolicy]
    faqs: List[FAQ]
    socialMedia: List[SocialMedia]
    contactInfo: List[ContactInfo]
    brandInfo: BrandInfo
    importantLinks: List[ImportantLink]
    totalProducts: int
    averagePrice: float
    categoriesCount: int

class AnalysisState(BaseModel):
    """Exact match for frontend AnalysisState interface"""
    isLoading: bool
    data: Optional[ShopifyInsights] = None
    error: Optional[str] = None

# Error Response Models
class ErrorResponse(BaseModel):
    """Standard error response"""
    detail: str
    error_code: Optional[str] = None
    timestamp: datetime = datetime.now()

# Database Models (internal use only)
class StoreAnalysisDB(BaseModel):
    """Database model for store analysis"""
    id: str
    store_url: str
    analysis_data: Dict[str, Any]
    created_at: datetime
    updated_at: datetime