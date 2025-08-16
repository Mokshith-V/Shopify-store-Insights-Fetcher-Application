# services/database.py
import aiomysql
import json
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
import uuid

from config.settings import settings

logger = logging.getLogger(__name__)

class DatabaseManager:
    """Service for managing MySQL database operations"""
    
    def __init__(self):
        self.pool = None
    
    async def get_pool(self):
        """Get or create database connection pool"""
        if not self.pool:
            try:
                self.pool = await aiomysql.create_pool(
                    host=settings.DB_HOST,
                    port=settings.DB_PORT,
                    user=settings.DB_USER,
                    password=settings.DB_PASSWORD,
                    db=settings.DB_NAME,
                    charset='utf8mb4',
                    cursorclass=aiomysql.DictCursor,
                    autocommit=True,
                    minsize=1,
                    maxsize=10
                )
                logger.info("Database connection pool created successfully")
            except Exception as e:
                logger.error(f"Failed to create database pool: {e}")
                raise
        return self.pool
    
    async def initialize_database(self):
        """Initialize database tables"""
        pool = await self.get_pool()
        
        # SQL for creating tables
        create_tables_sql = [
            """
            CREATE TABLE IF NOT EXISTS store_analyses (
                id VARCHAR(36) PRIMARY KEY,
                store_url VARCHAR(255) NOT NULL,
                analysis_data LONGTEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                INDEX idx_store_url (store_url),
                INDEX idx_created_at (created_at)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
            """,
            """
            CREATE TABLE IF NOT EXISTS products (
                id VARCHAR(36) PRIMARY KEY,
                analysis_id VARCHAR(36) NOT NULL,
                product_id VARCHAR(100),
                name VARCHAR(500) NOT NULL,
                price VARCHAR(50),
                compare_at_price VARCHAR(50),
                description TEXT,
                image_url TEXT,
                category VARCHAR(100),
                in_stock BOOLEAN DEFAULT TRUE,
                product_url TEXT,
                tags JSON,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (analysis_id) REFERENCES store_analyses(id) ON DELETE CASCADE,
                INDEX idx_analysis_id (analysis_id),
                INDEX idx_category (category),
                INDEX idx_name (name(100))
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
            """,
            """
            CREATE TABLE IF NOT EXISTS hero_products (
                id VARCHAR(36) PRIMARY KEY,
                analysis_id VARCHAR(36) NOT NULL,
                hero_id VARCHAR(50) NOT NULL,
                name VARCHAR(500) NOT NULL,
                price VARCHAR(50),
                image_url TEXT,
                position INT DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (analysis_id) REFERENCES store_analyses(id) ON DELETE CASCADE,
                INDEX idx_analysis_id (analysis_id)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
            """,
            """
            CREATE TABLE IF NOT EXISTS store_policies (
                id VARCHAR(36) PRIMARY KEY,
                analysis_id VARCHAR(36) NOT NULL,
                policy_id VARCHAR(50) NOT NULL,
                name VARCHAR(500) NOT NULL,
                content TEXT,
                last_updated VARCHAR(50),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (analysis_id) REFERENCES store_analyses(id) ON DELETE CASCADE,
                INDEX idx_analysis_id (analysis_id)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
            """,
            """
            CREATE TABLE IF NOT EXISTS brand_faqs (
                id VARCHAR(36) PRIMARY KEY,
                analysis_id VARCHAR(36) NOT NULL,
                faq_id VARCHAR(50) NOT NULL,
                question TEXT NOT NULL,
                answer TEXT NOT NULL,
                category VARCHAR(100) DEFAULT 'General',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (analysis_id) REFERENCES store_analyses(id) ON DELETE CASCADE,
                INDEX idx_analysis_id (analysis_id),
                INDEX idx_category (category)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
            """,
            """
            CREATE TABLE IF NOT EXISTS social_media (
                id VARCHAR(36) PRIMARY KEY,
                analysis_id VARCHAR(36) NOT NULL,
                platform VARCHAR(100) NOT NULL,
                handle VARCHAR(200),
                url TEXT,
                verified BOOLEAN DEFAULT FALSE,
                follower_count INT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (analysis_id) REFERENCES store_analyses(id) ON DELETE CASCADE,
                INDEX idx_analysis_id (analysis_id),
                INDEX idx_platform (platform)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
            """,
            """
            CREATE TABLE IF NOT EXISTS contact_information (
                id VARCHAR(36) PRIMARY KEY,
                analysis_id VARCHAR(36) NOT NULL,
                contact_type VARCHAR(100) NOT NULL,
                value VARCHAR(500) NOT NULL,
                label VARCHAR(200),
                is_primary BOOLEAN DEFAULT FALSE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (analysis_id) REFERENCES store_analyses(id) ON DELETE CASCADE,
                INDEX idx_analysis_id (analysis_id),
                INDEX idx_contact_type (contact_type)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
            """,
            """
            CREATE TABLE IF NOT EXISTS important_links (
                id VARCHAR(36) PRIMARY KEY,
                analysis_id VARCHAR(36) NOT NULL,
                link_id VARCHAR(50) NOT NULL,
                name VARCHAR(300) NOT NULL,
                url TEXT NOT NULL,
                category VARCHAR(100),
                description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (analysis_id) REFERENCES store_analyses(id) ON DELETE CASCADE,
                INDEX idx_analysis_id (analysis_id),
                INDEX idx_category (category)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
            """
        ]
        
        async with pool.acquire() as conn:
            async with conn.cursor() as cursor:
                for sql in create_tables_sql:
                    try:
                        await cursor.execute(sql)
                        logger.info("Table created/verified successfully")
                    except Exception as e:
                        logger.error(f"Error creating table: {e}")
                        raise
    
    async def save_analysis(self, store_url: str, processed_data: Dict[str, Any]) -> str:
        """Save complete store analysis to database"""
        pool = await self.get_pool()
        analysis_id = str(uuid.uuid4())
        
        try:
            async with pool.acquire() as conn:
                async with conn.cursor() as cursor:
                    # Save main analysis record
                    analysis_data = {
                        'storeName': processed_data.get('storeName', ''),
                        'totalProducts': processed_data.get('totalProducts', 0),
                        'averagePrice': processed_data.get('averagePrice', 0.0),
                        'categoriesCount': processed_data.get('categoriesCount', 0),
                        'brandInfo': processed_data.get('brandInfo', {})
                    }
                    
                    await cursor.execute(
                        """
                        INSERT INTO store_analyses (id, store_url, analysis_data)
                        VALUES (%s, %s, %s)
                        """,
                        (analysis_id, store_url, json.dumps(analysis_data, default=str))
                    )
                    
                    # Save products
                    products = processed_data.get('products', [])
                    if products:
                        product_values = []
                        for product in products:
                            product_values.append((
                                str(uuid.uuid4()),
                                analysis_id,
                                product.get('id', ''),
                                product.get('name', 'Unknown'),
                                product.get('price'),
                                product.get('compareAtPrice'),
                                product.get('description'),
                                product.get('image'),
                                product.get('category'),
                                product.get('inStock', True)
                            ))
                        
                        await cursor.executemany(
                            """
                            INSERT INTO products (id, analysis_id, product_id, name, price, 
                                                compare_at_price, description, image_url, category, in_stock)
                            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                            """,
                            product_values
                        )
                    
                    # Save hero products
                    hero_products = processed_data.get('heroProducts', [])
                    if hero_products:
                        hero_values = []
                        for hero in hero_products:
                            hero_values.append((
                                str(uuid.uuid4()),
                                analysis_id,
                                hero.get('id', ''),
                                hero.get('name', 'Unknown'),
                                hero.get('price'),
                                hero.get('image'),
                                hero.get('position', 1)
                            ))
                        
                        await cursor.executemany(
                            """
                            INSERT INTO hero_products (id, analysis_id, hero_id, name, price, image_url, position)
                            VALUES (%s, %s, %s, %s, %s, %s, %s)
                            """,
                            hero_values
                        )
                    
                    # Save policies
                    policies = processed_data.get('policies', [])
                    if policies:
                        policy_values = []
                        for policy in policies:
                            policy_values.append((
                                str(uuid.uuid4()),
                                analysis_id,
                                policy.get('id', ''),
                                policy.get('name', 'Policy'),
                                policy.get('content'),
                                policy.get('lastUpdated')
                            ))
                        
                        await cursor.executemany(
                            """
                            INSERT INTO store_policies (id, analysis_id, policy_id, name, content, last_updated)
                            VALUES (%s, %s, %s, %s, %s, %s)
                            """,
                            policy_values
                        )
                    
                    # Save FAQs
                    faqs = processed_data.get('faqs', [])
                    if faqs:
                        faq_values = []
                        for faq in faqs:
                            faq_values.append((
                                str(uuid.uuid4()),
                                analysis_id,
                                faq.get('id', ''),
                                faq.get('question', 'Question'),
                                faq.get('answer', 'Answer'),
                                faq.get('category', 'General')
                            ))
                        
                        await cursor.executemany(
                            """
                            INSERT INTO brand_faqs (id, analysis_id, faq_id, question, answer, category)
                            VALUES (%s, %s, %s, %s, %s, %s)
                            """,
                            faq_values
                        )
                    
                    # Save social media
                    social_media = processed_data.get('socialMedia', [])
                    if social_media:
                        social_values = []
                        for social in social_media:
                            social_values.append((
                                str(uuid.uuid4()),
                                analysis_id,
                                social.get('platform', 'unknown'),
                                social.get('handle'),
                                social.get('url'),
                                social.get('verified', False),
                                social.get('followerCount')
                            ))
                        
                        await cursor.executemany(
                            """
                            INSERT INTO social_media (id, analysis_id, platform, handle, url, verified, follower_count)
                            VALUES (%s, %s, %s, %s, %s, %s, %s)
                            """,
                            social_values
                        )
                    
                    # Save contact information
                    contacts = processed_data.get('contactInfo', [])
                    if contacts:
                        contact_values = []
                        for contact in contacts:
                            contact_values.append((
                                str(uuid.uuid4()),
                                analysis_id,
                                contact.get('type', 'general'),
                                contact.get('value', 'N/A'),
                                contact.get('label'),
                                contact.get('primary', False)
                            ))
                        
                        await cursor.executemany(
                            """
                            INSERT INTO contact_information (id, analysis_id, contact_type, value, label, is_primary)
                            VALUES (%s, %s, %s, %s, %s, %s)
                            """,
                            contact_values
                        )
                    
                    # Save important links
                    links = processed_data.get('importantLinks', [])
                    if links:
                        link_values = []
                        for link in links:
                            link_values.append((
                                str(uuid.uuid4()),
                                analysis_id,
                                link.get('id', ''),
                                link.get('name', 'Link'),
                                link.get('url', ''),
                                link.get('category', 'general'),
                                link.get('description', '')
                            ))
                        
                        await cursor.executemany(
                            """
                            INSERT INTO important_links (id, analysis_id, link_id, name, url, category, description)
                            VALUES (%s, %s, %s, %s, %s, %s, %s)
                            """,
                            link_values
                        )
                    
                    logger.info(f"Successfully saved analysis {analysis_id} to database")
                    return analysis_id
                    
        except Exception as e:
            logger.error(f"Error saving analysis to database: {e}")
            raise
    
    async def get_recent_analysis(self, store_url: str, hours: int = 24) -> Optional[Dict[str, Any]]:
        """Get recent analysis for a store if it exists"""
        pool = await self.get_pool()
        
        try:
            async with pool.acquire() as conn:
                async with conn.cursor() as cursor:
                    # Check for recent analysis
                    await cursor.execute(
                        """
                        SELECT id, analysis_data, created_at 
                        FROM store_analyses 
                        WHERE store_url = %s 
                        AND created_at > DATE_SUB(NOW(), INTERVAL %s HOUR)
                        ORDER BY created_at DESC 
                        LIMIT 1
                        """,
                        (store_url, hours)
                    )
                    
                    result = await cursor.fetchone()
                    if not result:
                        return None
                    
                    analysis_id = result['id']
                    analysis_data = json.loads(result['analysis_data'])
                    created_at = result['created_at']
                    
                    # Get all related data
                    complete_analysis = await self.get_complete_analysis(analysis_id)
                    if complete_analysis:
                        complete_analysis['lastAnalyzed'] = created_at.isoformat()
                        return complete_analysis
                    
                    return None
                    
        except Exception as e:
            logger.error(f"Error getting recent analysis: {e}")
            return None
    
    async def get_complete_analysis(self, analysis_id: str) -> Optional[Dict[str, Any]]:
        """Get complete analysis data by ID"""
        pool = await self.get_pool()
        
        try:
            async with pool.acquire() as conn:
                async with conn.cursor() as cursor:
                    # Get main analysis
                    await cursor.execute(
                        "SELECT * FROM store_analyses WHERE id = %s",
                        (analysis_id,)
                    )
                    main_result = await cursor.fetchone()
                    
                    if not main_result:
                        return None
                    
                    analysis_data = json.loads(main_result['analysis_data'])
                    
                    # Get products
                    await cursor.execute(
                        """
                        SELECT product_id as id, name, price, compare_at_price as compareAtPrice, 
                               description, image_url as image, category, in_stock as inStock
                        FROM products WHERE analysis_id = %s ORDER BY name
                        """,
                        (analysis_id,)
                    )
                    products = await cursor.fetchall()
                    
                    # Get hero products
                    await cursor.execute(
                        """
                        SELECT hero_id as id, name, price, image_url as image, position
                        FROM hero_products WHERE analysis_id = %s ORDER BY position
                        """,
                        (analysis_id,)
                    )
                    hero_products = await cursor.fetchall()
                    
                    # Get policies
                    await cursor.execute(
                        """
                        SELECT policy_id as id, name, content, last_updated as lastUpdated
                        FROM store_policies WHERE analysis_id = %s
                        """,
                        (analysis_id,)
                    )
                    policies = await cursor.fetchall()
                    
                    # Get FAQs
                    await cursor.execute(
                        """
                        SELECT faq_id as id, question, answer, category
                        FROM brand_faqs WHERE analysis_id = %s
                        """,
                        (analysis_id,)
                    )
                    faqs = await cursor.fetchall()
                    
                    # Get social media
                    await cursor.execute(
                        """
                        SELECT platform, handle, url, verified, follower_count as followerCount
                        FROM social_media WHERE analysis_id = %s
                        """,
                        (analysis_id,)
                    )
                    social_media = await cursor.fetchall()
                    
                    # Get contact information
                    await cursor.execute(
                        """
                        SELECT contact_type as type, value, label, is_primary as primary
                        FROM contact_information WHERE analysis_id = %s
                        """,
                        (analysis_id,)
                    )
                    contact_info = await cursor.fetchall()
                    
                    # Get important links
                    await cursor.execute(
                        """
                        SELECT link_id as id, name, url, category, description
                        FROM important_links WHERE analysis_id = %s
                        """,
                        (analysis_id,)
                    )
                    important_links = await cursor.fetchall()
                    
                    # Compile complete response in frontend format
                    complete_analysis = {
                        'storeUrl': main_result['store_url'],
                        'storeName': analysis_data.get('storeName', ''),
                        'lastAnalyzed': main_result['created_at'].isoformat(),
                        'products': [dict(product) for product in products],
                        'heroProducts': [dict(hero) for hero in hero_products],
                        'policies': [dict(policy) for policy in policies],
                        'faqs': [dict(faq) for faq in faqs],
                        'socialMedia': [dict(social) for social in social_media],
                        'contactInfo': [dict(contact) for contact in contact_info],
                        'brandInfo': analysis_data.get('brandInfo', {}),
                        'importantLinks': [dict(link) for link in important_links],
                        'totalProducts': analysis_data.get('totalProducts', 0),
                        'averagePrice': analysis_data.get('averagePrice', 0.0),
                        'categoriesCount': analysis_data.get('categoriesCount', 0)
                    }
                    
                    return complete_analysis
                    
        except Exception as e:
            logger.error(f"Error getting complete analysis: {e}")
            return None
    
    async def get_analysis_by_id(self, analysis_id: str) -> Optional[Dict[str, Any]]:
        """Get analysis by ID (alias for get_complete_analysis)"""
        return await self.get_complete_analysis(analysis_id)
    
    async def list_analyses(self, limit: int = 10, offset: int = 0) -> List[Dict[str, Any]]:
        """List recent analyses with pagination"""
        pool = await self.get_pool()
        
        try:
            async with pool.acquire() as conn:
                async with conn.cursor() as cursor:
                    await cursor.execute(
                        """
                        SELECT id, store_url, created_at, 
                               JSON_EXTRACT(analysis_data, '$.totalProducts') as total_products,
                               JSON_EXTRACT(analysis_data, '$.storeName') as store_name
                        FROM store_analyses 
                        ORDER BY created_at DESC 
                        LIMIT %s OFFSET %s
                        """,
                        (limit, offset)
                    )
                    
                    results = await cursor.fetchall()
                    return [dict(result) for result in results]
                    
        except Exception as e:
            logger.error(f"Error listing analyses: {e}")
            return []
    
    async def delete_analysis(self, analysis_id: str) -> bool:
        """Delete an analysis and all related data"""
        pool = await self.get_pool()
        
        try:
            async with pool.acquire() as conn:
                async with conn.cursor() as cursor:
                    # Delete main analysis (cascade will handle related tables)
                    await cursor.execute(
                        "DELETE FROM store_analyses WHERE id = %s",
                        (analysis_id,)
                    )
                    
                    return cursor.rowcount > 0
                    
        except Exception as e:
            logger.error(f"Error deleting analysis: {e}")
            return False
    
    async def get_store_statistics(self) -> Dict[str, Any]:
        """Get general statistics about stored analyses"""
        pool = await self.get_pool()
        
        try:
            async with pool.acquire() as conn:
                async with conn.cursor() as cursor:
                    # Total analyses
                    await cursor.execute("SELECT COUNT(*) as total FROM store_analyses")
                    total_result = await cursor.fetchone()
                    
                    # Analyses in last 24 hours
                    await cursor.execute(
                        """
                        SELECT COUNT(*) as recent 
                        FROM store_analyses 
                        WHERE created_at > DATE_SUB(NOW(), INTERVAL 24 HOUR)
                        """
                    )
                    recent_result = await cursor.fetchone()
                    
                    # Total products
                    await cursor.execute("SELECT COUNT(*) as total_products FROM products")
                    products_result = await cursor.fetchone()
                    
                    return {
                        'total_analyses': total_result['total'],
                        'recent_analyses_24h': recent_result['recent'],
                        'total_products': products_result['total_products']
                    }
                    
        except Exception as e:
            logger.error(f"Error getting statistics: {e}")
            return {}
    
    async def close(self):
        """Close database connection pool"""
        if self.pool:
            self.pool.close()
            await self.pool.wait_closed()
            self.pool = None