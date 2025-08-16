# services/data_processor.py
import google.generativeai as genai
import json
import logging
from typing import Dict, List, Any, Optional
import asyncio
import re
from datetime import datetime

from config.settings import settings

logger = logging.getLogger(__name__)

class DataProcessor:
    """Service for processing and structuring scraped data using AI"""
    
    def __init__(self):
        # Configure Gemini AI
        genai.configure(api_key=settings.GEMINI_API_KEY)
        self.model = genai.GenerativeModel('gemini-1.5-flash')
    
    def clean_price(self, price_text: str) -> Optional[str]:
        """Clean and standardize price text"""
        if not price_text:
            return None
        
        # Remove extra whitespace and common prefixes
        price_text = price_text.strip()
        
        # Extract numbers and decimal points, keeping currency symbols
        price_match = re.search(r'[\$€£¥₹]?[\d,]+\.?\d*', price_text)
        if price_match:
            return price_match.group()
        
        return price_text
    
    def extract_currency(self, price_text: str) -> str:
        """Extract currency from price text"""
        if not price_text:
            return "USD"
        
        currency_symbols = {
            '$': 'USD',
            '€': 'EUR',
            '£': 'GBP',
            '¥': 'JPY',
            '₹': 'INR'
        }
        
        for symbol, currency in currency_symbols.items():
            if symbol in price_text:
                return currency
        
        return "USD"
    
    def calculate_average_price(self, products: List[Dict]) -> Optional[str]:
        """Calculate average price from products"""
        prices = []
        
        for product in products:
            price_text = product.get('price') or ''
            if price_text:
                # Extract numeric value
                price_numbers = re.findall(r'[\d,]+\.?\d*', price_text)
                if price_numbers:
                    try:
                        price_value = float(price_numbers[0].replace(',', ''))
                        prices.append(price_value)
                    except ValueError:
                        continue
        
        if prices:
            avg_price = sum(prices) / len(prices)
            # Get currency from first product
            currency = self.extract_currency(products[0].get('price', ''))
            symbol = {'USD': '$', 'EUR': '€', 'GBP': '£', 'JPY': '¥', 'INR': '₹'}.get(currency, '$')
            return f"{symbol}{avg_price:.2f}"
        
        return None
    
    async def process_products_with_ai(self, raw_products: List[Dict]) -> List[Dict]:
        """Process raw product data using AI for better structure and categorization"""
        if not raw_products:
            return []
        
        # Check if Gemini API key is available
        if not settings.GEMINI_API_KEY or settings.GEMINI_API_KEY == "your_gemini_api_key_here":
            logger.warning("Gemini API key not configured, using manual processing")
            return [self.process_product_manually(p) for p in raw_products]
        
        try:
            # Process products in smaller batches for better reliability
            batch_size = 5  # Reduced from 10
            processed_products = []
            
            for i in range(0, min(len(raw_products), 50), batch_size):  # Limit to first 50 products
                batch = raw_products[i:i + batch_size]
                
                prompt = f"""
                Please analyze and structure the following Shopify product data. Return a JSON array with cleaned and categorized products.
                
                For each product, extract and return EXACTLY this structure:
                {{
                    "id": "unique_product_id",
                    "name": "clean product name",
                    "price": "current price with currency symbol (e.g., $29.99)",
                    "compareAtPrice": "original price if on sale, null if not on sale",
                    "image": "product image URL",
                    "category": "inferred category (e.g., Clothing, Electronics, Beauty)",
                    "inStock": true or false,
                    "description": "brief product description"
                }}
                
                Raw product data:
                {json.dumps(batch, indent=2)}
                
                Return only valid JSON array, no additional text.
                """
                
                try:
                    response = await asyncio.to_thread(self.model.generate_content, prompt)
                    response_text = response.text.strip()
                    
                    # Clean response to extract JSON
                    if response_text.startswith('```json'):
                        response_text = response_text[7:-3]
                    elif response_text.startswith('```'):
                        response_text = response_text[3:-3]
                    
                    batch_products = json.loads(response_text)
                    processed_products.extend(batch_products)
                    
                    logger.info(f"AI processed batch {i//batch_size + 1} with {len(batch_products)} products")
                
                except Exception as e:
                    logger.error(f"AI processing failed for batch {i//batch_size + 1}: {e}")
                    # Fallback: process manually
                    for raw_product in batch:
                        processed_products.append(self.process_product_manually(raw_product))
                
                # Add delay between AI calls
                await asyncio.sleep(2)  # Increased delay
            
            # Process remaining products manually if we hit the limit
            if len(raw_products) > 50:
                logger.info(f"Processing remaining {len(raw_products) - 50} products manually")
                for raw_product in raw_products[50:]:
                    processed_products.append(self.process_product_manually(raw_product))
            
            logger.info(f"Processed {len(processed_products)} products total")
            return processed_products
            
        except Exception as e:
            logger.error(f"Error in AI product processing: {e}")
            # Fallback to manual processing for all products
            logger.info("Falling back to manual processing for all products")
            return [self.process_product_manually(p) for p in raw_products]
    
    def process_product_manually(self, raw_product: Dict) -> Dict:
        """Fallback manual product processing - returns frontend-compatible format"""
        try:
            # Handle both Shopify API format and scraped format
            if 'title' in raw_product:  # Shopify API format
                variants = raw_product.get('variants', [])
                first_variant = variants[0] if variants else {}
                
                return {
                    "id": str(raw_product.get('id', '')),
                    "name": raw_product.get('title', 'Unknown Product'),
                    "price": f"${first_variant.get('price', '0.00')}",
                    "compareAtPrice": f"${first_variant.get('compare_at_price')}" if first_variant.get('compare_at_price') else None,
                    "image": self.extract_first_image(raw_product.get('images', [])) or '',
                    "category": self.infer_category(raw_product.get('title', '')),
                    "inStock": raw_product.get('available', True),
                    "description": self.clean_html(raw_product.get('body_html', ''))[:200]
                }
            else:  # Scraped format
                return {
                    "id": str(raw_product.get('id', '')),
                    "name": raw_product.get('name', 'Unknown Product'),
                    "price": self.clean_price(raw_product.get('price')) or '$0.00',
                    "compareAtPrice": None,
                    "image": raw_product.get('image_url', ''),
                    "category": self.infer_category(raw_product.get('name', '')),
                    "inStock": True,
                    "description": raw_product.get('description', '')[:200]
                }
        except Exception as e:
            logger.error(f"Error processing product manually: {e}")
            return {
                "id": "unknown",
                "name": "Unknown Product",
                "price": "$0.00",
                "compareAtPrice": None,
                "image": "",
                "category": "General",
                "inStock": False,
                "description": ""
            }
    
    def clean_html(self, html_text: str) -> str:
        """Remove HTML tags from text"""
        if not html_text:
            return ""
        # Remove HTML tags
        clean = re.compile('<.*?>')
        return re.sub(clean, '', html_text).strip()
    
    def extract_price_from_variants(self, variants: List[Dict]) -> Optional[str]:
        """Extract price from Shopify product variants"""
        if not variants:
            return None
        
        first_variant = variants[0]
        price = first_variant.get('price')
        if price:
            return f"${price}"
        
        return None
    
    def extract_first_image(self, images: List[Dict]) -> Optional[str]:
        """Extract first image URL from Shopify images"""
        if not images:
            return None
        
        return images[0].get('src')
    
    def infer_category(self, product_name: str) -> str:
        """Infer product category from name"""
        name_lower = product_name.lower()
        
        categories = {
            'Clothing': ['shirt', 'dress', 'pants', 'jacket', 'sweater', 'hoodie', 'jeans'],
            'Footwear': ['shoes', 'boots', 'sneakers', 'sandals', 'heels'],
            'Beauty': ['cream', 'serum', 'makeup', 'lipstick', 'mascara', 'foundation'],
            'Accessories': ['bag', 'wallet', 'watch', 'jewelry', 'necklace', 'earrings'],
            'Electronics': ['phone', 'laptop', 'headphones', 'speaker', 'camera'],
            'Home': ['candle', 'pillow', 'decor', 'furniture', 'kitchen']
        }
        
        for category, keywords in categories.items():
            if any(keyword in name_lower for keyword in keywords):
                return category
        
        return 'General'
    
    async def process_policies_with_ai(self, raw_policies: List[Dict]) -> List[Dict]:
        """Process policies using AI to extract key information"""
        if not raw_policies:
            return []
        
        try:
            prompt = f"""
            Please analyze and clean the following store policy data. Return a JSON array with structured policies.
            
            For each policy, extract:
            - id: unique identifier
            - name: clean policy title
            - content: key points summary (max 500 chars)
            - lastUpdated: formatted date
            
            Policy data:
            {json.dumps(raw_policies, indent=2)}
            
            Return only valid JSON array.
            """
            
            response = await asyncio.to_thread(self.model.generate_content, prompt)
            response_text = response.text.strip()
            
            if response_text.startswith('```json'):
                response_text = response_text[7:-3]
            elif response_text.startswith('```'):
                response_text = response_text[3:-3]
            
            policies_data = json.loads(response_text)
            return policies_data
            
        except Exception as e:
            logger.error(f"AI policy processing failed: {e}")
            # Fallback to manual processing
            processed_policies = []
            for i, policy in enumerate(raw_policies):
                processed_policies.append({
                    "id": f"policy_{i+1}",
                    "name": policy.get('title', policy.get('policy_type', 'Policy')),
                    "content": policy.get('content', '')[:500],
                    "lastUpdated": datetime.now().strftime('%Y-%m-%d')
                })
            return processed_policies
    
    async def process_faqs_with_ai(self, raw_faqs: List[Dict]) -> List[Dict]:
        """Process FAQs using AI to improve structure and categorization"""
        if not raw_faqs:
            return []
        
        try:
            prompt = f"""
            Please analyze and improve the following FAQ data. Return a JSON array with well-structured FAQs.
            
            For each FAQ, provide:
            - id: unique identifier
            - question: clean, well-formatted question
            - answer: clear, concise answer
            - category: category like "Shipping", "Returns", "Payment", "General"
            
            FAQ data:
            {json.dumps(raw_faqs, indent=2)}
            
            Return only valid JSON array.
            """
            
            response = await asyncio.to_thread(self.model.generate_content, prompt)
            response_text = response.text.strip()
            
            if response_text.startswith('```json'):
                response_text = response_text[7:-3]
            elif response_text.startswith('```'):
                response_text = response_text[3:-3]
            
            faqs_data = json.loads(response_text)
            return faqs_data
            
        except Exception as e:
            logger.error(f"AI FAQ processing failed: {e}")
            # Fallback to manual processing
            processed_faqs = []
            for i, faq in enumerate(raw_faqs):
                processed_faqs.append({
                    "id": f"faq_{i+1}",
                    "question": faq.get('question', 'Question'),
                    "answer": faq.get('answer', 'Answer'),
                    "category": faq.get('category', 'General')
                })
            return processed_faqs
    
    async def process_brand_info_with_ai(self, raw_brand_info: Dict, store_url: str) -> Dict:
        """Process brand information using AI to extract comprehensive details"""
        try:
            prompt = f"""
            Please analyze the following brand information and store data to create a comprehensive brand profile.
            
            Store URL: {store_url}
            Raw brand data: {json.dumps(raw_brand_info, indent=2)}
            
            Extract and structure:
            - about: brand about text
            - description: concise brand description
            - founded: founding year if mentioned
            - headquarters: location if mentioned
            - mission: brand mission/values if available
            
            Return only valid JSON object.
            """
            
            response = await asyncio.to_thread(self.model.generate_content, prompt)
            response_text = response.text.strip()
            
            if response_text.startswith('```json'):
                response_text = response_text[7:-3]
            elif response_text.startswith('```'):
                response_text = response_text[3:-3]
            
            brand_data = json.loads(response_text)
            return brand_data
            
        except Exception as e:
            logger.error(f"AI brand processing failed: {e}")
            # Fallback
            return {
                "about": raw_brand_info.get('description', 'Online store specializing in quality products'),
                "description": raw_brand_info.get('about_text', raw_brand_info.get('description', 'E-commerce business')),
                "founded": raw_brand_info.get('established', None),
                "headquarters": None,
                "mission": raw_brand_info.get('mission', None)
            }
    
    async def process_store_data(self, raw_data: Dict[str, Any], store_url: str) -> Dict[str, Any]:
        """Main method to process all scraped data using AI - Returns frontend-compatible format"""
        logger.info("Starting AI-powered data processing...")
        
        try:
            # Process products with AI
            products = await self.process_products_with_ai(raw_data.get('products', []))
            
            # Process hero products
            hero_products = []
            raw_hero = raw_data.get('hero_products', [])
            for i, hero in enumerate(raw_hero[:5]):  # Limit to 5 hero products
                hero_products.append({
                    "id": f"hero_{i+1}",
                    "name": hero.get('name', 'Featured Product'),
                    "price": hero.get('price', '$0.00'),
                    "image": hero.get('image_url', ''),
                    "position": i + 1
                })
            
            # Process policies
            policies = []
            raw_policies = raw_data.get('policies', [])
            for i, policy in enumerate(raw_policies):
                policies.append({
                    "id": f"policy_{i+1}",
                    "name": policy.get('title', policy.get('policy_type', 'Policy')),
                    "content": policy.get('content', '')[:500],  # Truncate for frontend
                    "lastUpdated": datetime.now().strftime('%Y-%m-%d')
                })
            
            # Process FAQs
            faqs = []
            raw_faqs = raw_data.get('faqs', [])
            for i, faq in enumerate(raw_faqs):
                faqs.append({
                    "id": f"faq_{i+1}",
                    "question": faq.get('question', 'Question'),
                    "answer": faq.get('answer', 'Answer'),
                    "category": faq.get('category', 'General')
                })
            
            # Process social media
            social_media = []
            raw_social = raw_data.get('social_media', [])
            for social in raw_social:
                social_media.append({
                    "platform": social.get('platform', 'unknown').title(),
                    "handle": social.get('handle', ''),
                    "url": social.get('url', ''),
                    "verified": False,  # Default to false since we can't verify
                    "followerCount": None  # We don't scrape follower counts
                })
            
            # Process contact info
            contact_info = []
            raw_contacts = raw_data.get('contact_information', [])
            for i, contact in enumerate(raw_contacts):
                contact_info.append({
                    "type": contact.get('contact_type', 'email'),
                    "value": contact.get('value', ''),
                    "label": contact.get('label', contact.get('contact_type', 'Contact')),
                    "primary": i == 0  # First contact is primary
                })
            
            # Process brand info
            raw_brand = raw_data.get('brand_info', {})
            brand_info = {
                "about": raw_brand.get('description', 'Online store specializing in quality products'),
                "description": raw_brand.get('about_text', raw_brand.get('description', 'E-commerce business')),
                "founded": raw_brand.get('established', None),
                "headquarters": None,  # Usually not available from scraping
                "mission": raw_brand.get('mission', None)
            }
            
            # Process important links
            important_links = []
            base_url = store_url.rstrip('/')
            default_links = [
                {"name": "Order Tracking", "url": f"{base_url}/pages/track-order", "category": "support", "description": "Track your order status"},
                {"name": "Contact Us", "url": f"{base_url}/pages/contact", "category": "support", "description": "Get in touch with customer service"},
                {"name": "Size Guide", "url": f"{base_url}/pages/size-guide", "category": "info", "description": "Find your perfect size"},
                {"name": "Shipping Info", "url": f"{base_url}/pages/shipping", "category": "info", "description": "Shipping policies and delivery information"},
                {"name": "Return Policy", "url": f"{base_url}/pages/return-policy", "category": "legal", "description": "Return and exchange policies"}
            ]
            
            for i, link in enumerate(default_links):
                important_links.append({
                    "id": f"link_{i+1}",
                    "name": link["name"],
                    "url": link["url"],
                    "category": link["category"],
                    "description": link["description"]
                })
            
            # Calculate statistics
            total_products = len(products)
            
            # Calculate average price
            prices = []
            for product in products:
                price_text = product.get('price', '$0.00')
                # Extract numeric value
                price_numbers = re.findall(r'[\d.]+', price_text)
                if price_numbers:
                    try:
                        prices.append(float(price_numbers[0]))
                    except ValueError:
                        continue
            
            average_price = sum(prices) / len(prices) if prices else 0.0
            
            # Calculate categories count
            categories = set()
            for product in products:
                if product.get('category'):
                    categories.add(product['category'])
            categories_count = len(categories)
            
            # Extract store name from URL
            store_name = store_url.split('//')[1].split('.')[0] if '//' in store_url else store_url.split('.')[0]
            store_name = store_name.replace('-', ' ').replace('_', ' ').title()
            
            # Return data in EXACT frontend format
            processed_data = {
                'storeName': store_name,
                'products': products,
                'heroProducts': hero_products,
                'policies': policies,
                'faqs': faqs,
                'socialMedia': social_media,
                'contactInfo': contact_info,
                'brandInfo': brand_info,
                'importantLinks': important_links,
                'totalProducts': total_products,
                'averagePrice': round(average_price, 2),
                'categoriesCount': categories_count
            }
            
            logger.info("Data processing completed successfully")
            return processed_data
            
        except Exception as e:
            logger.error(f"Error in data processing: {e}")
            raise