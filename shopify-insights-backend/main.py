from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
from datetime import datetime
import asyncio
import logging
from typing import Optional

from models.schemas import StoreAnalysisRequest, ShopifyInsights
from services.scraper import ShopifyScraper
from services.data_processor import DataProcessor
from services.database import DatabaseManager
from config.settings import settings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Shopify Store Insights API",
    description="Analyze Shopify stores to extract insights, products, policies, and brand information",
    version="1.0.0"
)

# Add CORS middleware for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173", "*"],  # Add your frontend URLs
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
scraper = ShopifyScraper()
data_processor = DataProcessor()
db_manager = DatabaseManager()

@app.on_event("startup")
async def startup_event():
    """Initialize database on startup"""
    try:
        await db_manager.initialize_database()
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "message": "Shopify Store Insights API",
        "status": "active",
        "timestamp": datetime.now().isoformat()
    }

@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "api_status": "healthy",
        "database_status": "connected",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0"
    }

@app.post("/analyze-store", response_model=ShopifyInsights)
async def analyze_store(request: StoreAnalysisRequest):
    """
    Analyze a Shopify store and extract comprehensive insights
    Returns data in EXACT format expected by React frontend
    """
    try:
        # Validate and normalize URL
        store_url = scraper.normalize_url(request.store_url)
        logger.info(f"Starting analysis for store: {store_url}")
        
        # Check if analysis already exists and is recent
        existing_analysis = await db_manager.get_recent_analysis(store_url)
        if existing_analysis and not request.force_refresh:
            logger.info(f"Returning cached analysis for {store_url}")
            return existing_analysis
        
        # Step 1: Scrape raw data from the store
        logger.info("Step 1: Scraping store data...")
        raw_data = await scraper.scrape_store_data(store_url)
        
        if not raw_data:
            raise HTTPException(
                status_code=404,
                detail="Store not found or unable to access the website"
            )
        
        # Step 2: Process and structure the data using AI
        logger.info("Step 2: Processing data with AI...")
        processed_data = await data_processor.process_store_data(raw_data, store_url)
        
        # Step 3: Save to database
        logger.info("Step 3: Saving to database...")
        analysis_id = await db_manager.save_analysis(store_url, processed_data)
        
        # Step 4: Return in EXACT frontend format
        response = ShopifyInsights(
            storeUrl=store_url,
            storeName=processed_data.get('storeName', store_url.split('//')[1].split('.')[0].title()),
            lastAnalyzed=datetime.now().isoformat(),
            products=processed_data.get('products', []),
            heroProducts=processed_data.get('heroProducts', []),
            policies=processed_data.get('policies', []),
            faqs=processed_data.get('faqs', []),
            socialMedia=processed_data.get('socialMedia', []),
            contactInfo=processed_data.get('contactInfo', []),
            brandInfo=processed_data.get('brandInfo', {
                'about': 'Online store',
                'description': 'E-commerce business'
            }),
            importantLinks=processed_data.get('importantLinks', []),
            totalProducts=processed_data.get('totalProducts', 0),
            averagePrice=processed_data.get('averagePrice', 0.0),
            categoriesCount=processed_data.get('categoriesCount', 0)
        )
        
        logger.info(f"Analysis completed successfully for {store_url}")
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error analyzing store {request.store_url}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )

@app.get("/analysis/{analysis_id}")
async def get_analysis(analysis_id: str):
    """Retrieve a specific analysis by ID"""
    try:
        analysis = await db_manager.get_analysis_by_id(analysis_id)
        if not analysis:
            raise HTTPException(status_code=404, detail="Analysis not found")
        return analysis
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving analysis {analysis_id}: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/analyses")
async def list_analyses(limit: int = 10, offset: int = 0):
    """List recent analyses"""
    try:
        analyses = await db_manager.list_analyses(limit=limit, offset=offset)
        return {"analyses": analyses, "total": len(analyses)}
    except Exception as e:
        logger.error(f"Error listing analyses: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.delete("/analysis/{analysis_id}")
async def delete_analysis(analysis_id: str):
    """Delete a specific analysis"""
    try:
        success = await db_manager.delete_analysis(analysis_id)
        if not success:
            raise HTTPException(status_code=404, detail="Analysis not found")
        return {"message": "Analysis deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting analysis {analysis_id}: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

# Error handlers
@app.exception_handler(404)
async def not_found_handler(request, exc):
    return JSONResponse(
        status_code=404,
        content={"detail": "Store not found or unable to access"}
    )

@app.exception_handler(500)
async def internal_error_handler(request, exc):
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error occurred"}
    )
@app.post("/test-store")
async def test_store_analysis(request: StoreAnalysisRequest):
    """Test endpoint without AI processing"""
    try:
        store_url = scraper.normalize_url(request.store_url)
        logger.info(f"Testing analysis for store: {store_url}")
        
        # Just scrape and return raw data (no AI processing)
        raw_data = await scraper.scrape_store_data(store_url)
        
        if not raw_data:
            raise HTTPException(status_code=404, detail="Store not found")
        
        # Return simple summary
        return {
            "storeUrl": store_url,
            "storeName": store_url.split('//')[1].split('.')[0].title(),
            "lastAnalyzed": datetime.now().isoformat(),
            "totalProducts": len(raw_data.get('products', [])),
            "scraping_success": True,
            "message": "Raw data scraped successfully (no AI processing)"
        }
        
    except Exception as e:
        logger.error(f"Error in test analysis: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
