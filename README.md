# 🛍️ Shopify Store Insights Analyzer

An AI-powered full-stack application that analyzes Shopify stores to extract comprehensive insights including products, policies, FAQs, contact information, and brand details.

## 🌟 Features

- **🔍 Complete Store Analysis**: Extract products, policies, FAQs, social media, and contact information
- **🤖 AI-Powered Processing**: Uses Google Gemini 2.5 Flash for intelligent data structuring and categorization
- **⚡ Real-time Scraping**: Scrapes live data from Shopify stores using multiple extraction methods
- **💾 Database Persistence**: Stores analysis results in MySQL with full relational schema
- **🎨 Modern UI**: Beautiful React frontend with responsive design and real-time updates
- **📊 Rich Analytics**: Store overview with metrics, product categorization, and pricing analysis
- **🔄 Caching System**: Avoids re-analyzing recently processed stores
- **📱 Responsive Design**: Works perfectly on desktop, tablet, and mobile devices

## 🏗️ Architecture

### Frontend (React + TypeScript)
- **Framework**: React 18 with TypeScript
- **Styling**: Tailwind CSS with modern design system
- **Components**: Modular component architecture
- **State Management**: React hooks with proper error handling
- **API Integration**: RESTful API calls with comprehensive error handling

### Backend (Python + FastAPI)
- **Framework**: FastAPI with async/await architecture
- **Web Scraping**: BeautifulSoup + aiohttp for concurrent scraping
- **AI Processing**: Google Gemini 2.5 Flash for data structuring
- **Database**: MySQL with aiomysql for async operations
- **Validation**: Pydantic models for type-safe API contracts

### Database Schema
- **8 Related Tables**: Complete relational schema for all data types
- **Optimized Indexes**: For fast querying and retrieval
- **Foreign Key Constraints**: Data integrity and cascading operations

## 🚀 Quick Start

### Prerequisites
- **Node.js** 16+ for frontend
- **Python** 3.8+ for backend
- **MySQL** 8.0+ or Docker
- **Google Gemini API Key**

### 1. Clone Repository
```bash
git clone <repository-url>
cd shopify-insights-analyzer
```

### 2. Setup Backend
```bash
cd shopify-insights-backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Setup environment variables
cp .env.example .env
# Edit .env with your configuration
```

### 3. Setup Database
```bash
# Option 1: Docker (Recommended)
docker run --name shopify-mysql \
  -e MYSQL_ROOT_PASSWORD=rootpassword \
  -e MYSQL_DATABASE=shopify_insights \
  -e MYSQL_USER=shopify_user \
  -e MYSQL_PASSWORD=shopify_password \
  -p 3307:3306 \
  -d mysql:8.0

# Option 2: Local MySQL
mysql -u root -p
CREATE DATABASE shopify_insights CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'shopify_user'@'localhost' IDENTIFIED BY 'shopify_password';
GRANT ALL PRIVILEGES ON shopify_insights.* TO 'shopify_user'@'localhost';
```

### 4. Configure Environment
```bash
# Backend .env file
DB_HOST=localhost
DB_PORT=3307
DB_USER=shopify_user
DB_PASSWORD=shopify_password
DB_NAME=shopify_insights
GEMINI_API_KEY=your_gemini_api_key_here
```

### 5. Start Backend
```bash
python main.py
# Backend runs on http://localhost:8000
```

### 6. Setup Frontend
```bash
cd ../frontend  # Navigate to your React app directory

# Install dependencies
npm install

# Start development server
npm run dev
# Frontend runs on http://localhost:3000 or configured port
```

### 7. Test the Application
1. Open frontend in browser
2. Enter a Shopify store URL (e.g., `memy.co.in`)
3. Click "Analyze Store"
4. View comprehensive insights!

## 📊 API Documentation

### Main Endpoints

#### Analyze Store
```http
POST /analyze-store
Content-Type: application/json

{
  "store_url": "memy.co.in",
  "force_refresh": false
}
```

#### Health Check
```http
GET /health
```

#### List Analyses
```http
GET /analyses?limit=10&offset=0
```

### Response Format
```json
{
  "storeUrl": "https://memy.co.in",
  "storeName": "Memy",
  "lastAnalyzed": "2025-01-27T...",
  "totalProducts": 245,
  "averagePrice": 89.99,
  "categoriesCount": 12,
  "products": [...],
  "heroProducts": [...],
  "policies": [...],
  "faqs": [...],
  "socialMedia": [...],
  "contactInfo": [...],
  "brandInfo": {...},
  "importantLinks": [...]
}
```

## 🗂️ Project Structure

```
shopify-insights-analyzer/
├── shopify-insights-backend/          # Python FastAPI Backend
│   ├── config/
│   │   └── settings.py               # Application configuration
│   ├── models/
│   │   └── schemas.py                # Pydantic data models
│   ├── services/
│   │   ├── scraper.py                # Web scraping service
│   │   ├── data_processor.py         # AI data processing
│   │   └── database.py               # MySQL operations
│   ├── main.py                       # FastAPI application entry point
│   ├── requirements.txt              # Python dependencies
│   ├── .env                          # Environment variables
│   └── README.md                     # Backend documentation
├── frontend/                         # React TypeScript Frontend
│   ├── src/
│   │   ├── components/
│   │   │   ├── ShopifyAnalyzer.tsx   # Main analysis component
│   │   │   ├── StoreUrlForm.tsx      # URL input form
│   │   │   └── InsightsDashboard.tsx # Results display
│   │   ├── types/
│   │   │   └── shopify-insights.ts   # TypeScript interfaces
│   │   └── ...
│   ├── package.json                  # Frontend dependencies
│   └── ...
└── README.md                         # Project documentation
```

## 🔧 Configuration

### Environment Variables

#### Backend (.env)
```env
# Database Configuration
DB_HOST=localhost
DB_PORT=3307
DB_USER=shopify_user
DB_PASSWORD=shopify_password
DB_NAME=shopify_insights

# AI Configuration
GEMINI_API_KEY=your_gemini_api_key_here

# Application Settings
DEBUG=False
LOG_LEVEL=INFO
CACHE_EXPIRY_HOURS=24
```

#### Frontend (.env.local)
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## 🧪 Testing

### Backend Tests
```bash
cd shopify-insights-backend

# Test API health
curl http://localhost:8000/health

# Test store analysis
curl -X POST "http://localhost:8000/analyze-store" \
     -H "Content-Type: application/json" \
     -d '{"store_url": "memy.co.in"}'
```

### Frontend Tests
```bash
cd frontend
npm test
```

## 🚀 Deployment

### Option 1: Vercel (Frontend) + Railway (Backend)

#### Deploy Frontend to Vercel
```bash
cd frontend
npm install -g vercel
vercel --prod
```

#### Deploy Backend to Railway
```bash
cd shopify-insights-backend
npm install -g @railway/cli
railway login
railway init
railway up
```

### Option 2: Full Vercel Deployment
Use the serverless function approach for a complete Vercel deployment.

## 🐛 Troubleshooting

### Common Issues

#### Database Connection Error
```bash
# Check if MySQL is running
docker ps  # For Docker
systemctl status mysql  # For local MySQL

# Verify credentials in .env file
# Check if database exists
```

#### Gemini API Error
```bash
# Verify API key is correct
# Check API quota limits
# Ensure internet connectivity
```

#### CORS Issues
```bash
# Verify CORS_ORIGINS in settings.py
# Check frontend URL is allowed
# Restart backend after changes
```

#### Port Conflicts
```bash
# Check what's using port 3306/8000
netstat -ano | findstr :3306
netstat -ano | findstr :8000

# Use different ports if needed
```

## 🔍 Data Sources

The application extracts data from multiple sources:
- **Shopify Products API**: `/products.json` endpoint
- **Store Pages**: Homepage, about, contact, policies
- **Meta Tags**: SEO and social media information
- **Structured Data**: JSON-LD and microdata
- **Social Links**: Footer and header social media links

## 🤖 AI Processing

The application uses Google Gemini 2.5 Flash for:
- **Product Categorization**: Intelligent category inference
- **Data Cleaning**: Removing HTML, standardizing formats
- **Content Extraction**: Key information from unstructured text
- **Brand Analysis**: Extracting mission, values, and descriptions

## 📈 Performance

- **Concurrent Scraping**: Multiple pages processed simultaneously
- **Batch Processing**: Products processed in optimized batches
- **Caching**: Recent analyses cached for 24 hours
- **Rate Limiting**: Respectful scraping with delays
- **Error Recovery**: Fallback processing when AI fails

## 🔒 Security

- **Input Validation**: All URLs and data validated
- **SQL Injection Protection**: Parameterized queries
- **CORS Protection**: Configured for specific origins
- **Rate Limiting**: API rate limiting implemented
- **Error Handling**: No sensitive information in error messages

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Commit changes: `git commit -m 'Add amazing feature'`
4. Push to branch: `git push origin feature/amazing-feature`
5. Open a Pull Request

## 📋 Roadmap

- [ ] **Multi-platform Support**: Extend beyond Shopify
- [ ] **Advanced Analytics**: Sales trends, competitor analysis
- [ ] **Export Options**: PDF reports, CSV exports
- [ ] **Real-time Monitoring**: Track store changes
- [ ] **Batch Analysis**: Analyze multiple stores
- [ ] **API Rate Limiting**: Enhanced rate limiting
- [ ] **User Authentication**: Multi-user support

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Shopify** for providing accessible product APIs
- **Google** for Gemini AI API
- **FastAPI** team for the excellent framework
- **React** team for the frontend framework
- **Tailwind CSS** for the styling system

## 📞 Support

For support and questions:
- **Create an issue** in this repository
- **Check the troubleshooting guide** above
- **Review the API documentation** at `/docs` endpoint

## 🏆 Demo

Try the live demo: [Your Deployed URL]

Example stores to test:
- `memy.co.in` - Beauty products
- `hairoriginals.com` - Hair care
- `colourpop.com` - Cosmetics

---

**Built with ❤️ for the DeepSolv Hackathon**