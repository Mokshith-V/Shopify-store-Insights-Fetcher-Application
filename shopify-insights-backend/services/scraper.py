# services/scraper.py
import aiohttp
import asyncio
from bs4 import BeautifulSoup
import json
import re
from typing import Dict, List, Optional, Any
import logging
from urllib.parse import urljoin, urlparse
import time

logger = logging.getLogger(__name__)

class ShopifyScraper:
    """Service for scraping Shopify store data"""
    
    def __init__(self):
        self.session = None
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
        }
    
    async def get_session(self):
        """Get or create aiohttp session"""
        if not self.session:
            timeout = aiohttp.ClientTimeout(total=30)
            self.session = aiohttp.ClientSession(
                headers=self.headers,
                timeout=timeout
            )
        return self.session
    
    def normalize_url(self, url: str) -> str:
        """Normalize and validate store URL"""
        url = url.strip()
        
        # Remove protocol if present
        if url.startswith('http://'):
            url = url[7:]
        elif url.startswith('https://'):
            url = url[8:]
        
        # Remove www. if present
        if url.startswith('www.'):
            url = url[4:]
        
        # Add https protocol
        url = f"https://{url}"
        
        # Remove trailing slash
        if url.endswith('/'):
            url = url[:-1]
            
        return url
    
    async def fetch_page(self, url: str) -> Optional[str]:
        """Fetch a single page with error handling"""
        try:
            session = await self.get_session()
            async with session.get(url) as response:
                if response.status == 200:
                    content = await response.text()
                    return content
                else:
                    logger.warning(f"Failed to fetch {url}: HTTP {response.status}")
                    return None
        except Exception as e:
            logger.error(f"Error fetching {url}: {str(e)}")
            return None
    
    async def fetch_json_endpoint(self, base_url: str, endpoint: str) -> Optional[Dict]:
        """Fetch JSON data from Shopify endpoints"""
        try:
            url = urljoin(base_url, endpoint)
            session = await self.get_session()
            async with session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    return data
                else:
                    logger.warning(f"Failed to fetch JSON from {url}: HTTP {response.status}")
                    return None
        except Exception as e:
            logger.error(f"Error fetching JSON from {endpoint}: {str(e)}")
            return None
    
    async def scrape_products_json(self, base_url: str) -> List[Dict]:
        """Scrape products using Shopify's products.json endpoint"""
        products = []
        page = 1
        limit = 250  # Shopify's max limit per page
        
        while True:
            endpoint = f"/products.json?limit={limit}&page={page}"
            data = await self.fetch_json_endpoint(base_url, endpoint)
            
            if not data or 'products' not in data:
                break
            
            page_products = data['products']
            if not page_products:
                break
            
            products.extend(page_products)
            
            # If we got less than the limit, we've reached the end
            if len(page_products) < limit:
                break
            
            page += 1
            
            # Add small delay to be respectful
            await asyncio.sleep(0.5)
        
        logger.info(f"Scraped {len(products)} products from JSON endpoint")
        return products
    
    async def scrape_homepage_content(self, base_url: str) -> Dict[str, Any]:
        """Scrape homepage for hero products and general info"""
        content = await self.fetch_page(base_url)
        if not content:
            return {}
        
        soup = BeautifulSoup(content, 'html.parser')
        homepage_data = {}
        
        # Extract hero products (featured products on homepage)
        hero_products = []
        
        # Common selectors for featured products
        featured_selectors = [
            '.featured-product',
            '.hero-product',
            '.product-item',
            '.product-card',
            '[data-product-id]'
        ]
        
        for selector in featured_selectors:
            elements = soup.select(selector)
            for element in elements[:6]:  # Limit to first 6
                product = self.extract_product_from_element(element, base_url)
                if product and product not in hero_products:
                    hero_products.append(product)
        
        homepage_data['hero_products'] = hero_products
        
        # Extract brand information from homepage
        brand_info = {}
        
        # Try to get brand name from title or h1
        title = soup.find('title')
        if title:
            brand_info['name'] = title.get_text().strip()
        
        # Look for about/description text
        about_selectors = [
            '.about-text',
            '.brand-description',
            '.hero-text',
            '.intro-text'
        ]
        
        for selector in about_selectors:
            element = soup.select_one(selector)
            if element:
                brand_info['description'] = element.get_text().strip()
                break
        
        homepage_data['brand_info'] = brand_info
        
        return homepage_data
    
    def extract_product_from_element(self, element, base_url: str) -> Optional[Dict]:
        """Extract product information from HTML element"""
        try:
            product = {}
            
            # Product name
            name_selectors = ['.product-title', '.product-name', 'h3', 'h4', '.title']
            for selector in name_selectors:
                name_elem = element.select_one(selector)
                if name_elem:
                    product['name'] = name_elem.get_text().strip()
                    break
            
            # Product price
            price_selectors = ['.price', '.product-price', '.money', '[data-price]']
            for selector in price_selectors:
                price_elem = element.select_one(selector)
                if price_elem:
                    product['price'] = price_elem.get_text().strip()
                    break
            
            # Product image
            img_elem = element.select_one('img')
            if img_elem:
                img_src = img_elem.get('src') or img_elem.get('data-src')
                if img_src:
                    product['image_url'] = urljoin(base_url, img_src)
            
            # Product link
            link_elem = element.select_one('a')
            if link_elem:
                href = link_elem.get('href')
                if href:
                    product['product_url'] = urljoin(base_url, href)
            
            return product if product.get('name') else None
            
        except Exception as e:
            logger.error(f"Error extracting product from element: {str(e)}")
            return None
    
    async def scrape_policies(self, base_url: str) -> List[Dict]:
        """Scrape store policies"""
        policies = []
        
        # Common policy pages
        policy_pages = [
            '/pages/privacy-policy',
            '/pages/return-policy',
            '/pages/refund-policy',
            '/pages/shipping-policy',
            '/pages/terms-of-service',
            '/policies/privacy-policy',
            '/policies/return-policy',
            '/policies/refund-policy'
        ]
        
        for page in policy_pages:
            content = await self.fetch_page(urljoin(base_url, page))
            if content:
                soup = BeautifulSoup(content, 'html.parser')
                
                # Extract policy content
                policy_content = ""
                content_selectors = ['.policy-content', '.page-content', '.main-content', 'main']
                
                for selector in content_selectors:
                    content_elem = soup.select_one(selector)
                    if content_elem:
                        policy_content = content_elem.get_text().strip()
                        break
                
                if policy_content:
                    policy_type = page.split('/')[-1].replace('-policy', '').replace('-', '_')
                    policies.append({
                        'policy_type': policy_type,
                        'title': policy_type.replace('_', ' ').title(),
                        'content': policy_content[:1000],  # Limit content length
                        'url': urljoin(base_url, page)
                    })
                
                # Add delay between requests
                await asyncio.sleep(0.5)
        
        return policies
    
    async def scrape_contact_and_social(self, base_url: str) -> Dict[str, List[Dict]]:
        """Scrape contact information and social media links"""
        # Try multiple pages for contact info
        contact_pages = [
            '/',
            '/pages/contact',
            '/pages/about',
            '/contact',
            '/about'
        ]
        
        contact_info = []
        social_media = []
        
        for page in contact_pages:
            content = await self.fetch_page(urljoin(base_url, page))
            if not content:
                continue
            
            soup = BeautifulSoup(content, 'html.parser')
            
            # Extract email addresses
            email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
            emails = re.findall(email_pattern, content)
            for email in set(emails):
                contact_info.append({
                    'contact_type': 'email',
                    'value': email,
                    'label': 'Email'
                })
            
            # Extract phone numbers
            phone_pattern = r'[\+]?[1-9]?[\s\-\(\)]?[0-9]{3}[\s\-\(\)]?[0-9]{3}[\s\-]?[0-9]{4}'
            phones = re.findall(phone_pattern, content)
            for phone in set(phones):
                if len(phone.strip()) >= 10:
                    contact_info.append({
                        'contact_type': 'phone',
                        'value': phone.strip(),
                        'label': 'Phone'
                    })
            
            # Extract social media links
            social_platforms = {
                'instagram.com': 'instagram',
                'facebook.com': 'facebook',
                'twitter.com': 'twitter',
                'tiktok.com': 'tiktok',
                'youtube.com': 'youtube',
                'linkedin.com': 'linkedin'
            }
            
            links = soup.find_all('a', href=True)
            for link in links:
                href = link['href']
                for platform_url, platform_name in social_platforms.items():
                    if platform_url in href:
                        # Extract handle from URL
                        handle = href.split(platform_url)[-1].strip('/').split('/')[0]
                        if handle and handle not in ['', '?', '#']:
                            social_media.append({
                                'platform': platform_name,
                                'handle': f"@{handle}" if not handle.startswith('@') else handle,
                                'url': href
                            })
            
            await asyncio.sleep(0.5)
        
        return {
            'contact_information': contact_info,
            'social_media': social_media
        }
    
    async def scrape_faqs(self, base_url: str) -> List[Dict]:
        """Scrape FAQ information"""
        faq_pages = [
            '/pages/faq',
            '/pages/frequently-asked-questions',
            '/faq',
            '/help'
        ]
        
        faqs = []
        
        for page in faq_pages:
            content = await self.fetch_page(urljoin(base_url, page))
            if not content:
                continue
            
            soup = BeautifulSoup(content, 'html.parser')
            
            # Look for FAQ structures
            faq_items = soup.find_all(['details', '.faq-item', '.question'])
            
            for item in faq_items:
                question = ""
                answer = ""
                
                if item.name == 'details':
                    summary = item.find('summary')
                    if summary:
                        question = summary.get_text().strip()
                        # Remove summary to get answer
                        summary.decompose()
                        answer = item.get_text().strip()
                else:
                    # Try to find question and answer patterns
                    question_elem = item.select_one('.question, .faq-question, h3, h4')
                    if question_elem:
                        question = question_elem.get_text().strip()
                        
                        # Look for answer in next sibling or within same element
                        answer_elem = (item.select_one('.answer, .faq-answer') or 
                                     question_elem.find_next_sibling())
                        if answer_elem:
                            answer = answer_elem.get_text().strip()
                
                if question and answer:
                    faqs.append({
                        'question': question,
                        'answer': answer,
                        'category': 'General'
                    })
            
            await asyncio.sleep(0.5)
            
            if faqs:  # If we found FAQs, no need to check other pages
                break
        
        return faqs
    
    async def scrape_store_data(self, store_url: str) -> Optional[Dict[str, Any]]:
        """Main method to scrape all store data"""
        start_time = time.time()
        
        try:
            logger.info(f"Starting comprehensive scraping for {store_url}")
            
            # Normalize URL
            base_url = self.normalize_url(store_url)
            
            # Test if site is accessible
            test_content = await self.fetch_page(base_url)
            if not test_content:
                logger.error(f"Cannot access store: {store_url}")
                return None
            
            # Run all scraping tasks concurrently
            tasks = [
                self.scrape_products_json(base_url),
                self.scrape_homepage_content(base_url),
                self.scrape_policies(base_url),
                self.scrape_contact_and_social(base_url),
                self.scrape_faqs(base_url)
            ]
            
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Process results
            products = results[0] if not isinstance(results[0], Exception) else []
            homepage_data = results[1] if not isinstance(results[1], Exception) else {}
            policies = results[2] if not isinstance(results[2], Exception) else []
            contact_social = results[3] if not isinstance(results[3], Exception) else {}
            faqs = results[4] if not isinstance(results[4], Exception) else []
            
            # Compile all data
            scraped_data = {
                'store_url': store_url,
                'products': products,
                'hero_products': homepage_data.get('hero_products', []),
                'brand_info': homepage_data.get('brand_info', {}),
                'policies': policies,
                'contact_information': contact_social.get('contact_information', []),
                'social_media': contact_social.get('social_media', []),
                'faqs': faqs,
                'scraping_timestamp': time.time(),
                'processing_time': time.time() - start_time
            }
            
            logger.info(f"Scraping completed in {scraped_data['processing_time']:.2f} seconds")
            logger.info(f"Found: {len(products)} products, {len(policies)} policies, {len(faqs)} FAQs")
            
            return scraped_data
            
        except Exception as e:
            logger.error(f"Error during scraping: {str(e)}")
            return None
        finally:
            # Close session if it exists
            if self.session:
                await self.session.close()
                self.session = None