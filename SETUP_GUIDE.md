# FinPulse India - Complete Setup Guide

## 🚀 Quick Start

Your FinPulse India project is now fully set up and ready to run! Here's how to get started:

### Method 1: Using the Startup Scripts (Recommended)

**Option A: Using Batch File (Simple)**
```bash
# Double-click on start_finpulse.bat
# OR run from command line:
start_finpulse.bat
```

**Option B: Using PowerShell Script**
```powershell
# Run in PowerShell:
.\start_finpulse.ps1
```

### Method 2: Manual Start

**Backend Server:**
```bash
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

**Frontend Server (in a new terminal):**
```bash
cd frontend
python server.py
```

## 📍 Access Points

Once both servers are running:

- **Frontend Application**: [http://localhost:3000](http://localhost:3000)
- **Backend API**: [http://localhost:8000](http://localhost:8000)
- **API Documentation**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **API Redoc**: [http://localhost:8000/redoc](http://localhost:8000/redoc)

## 🛠 What's Included

### Backend Features
- ✅ FastAPI REST API server
- ✅ SQLite database with SQLAlchemy ORM
- ✅ User authentication with JWT
- ✅ Market data endpoints
- ✅ News analysis with NLP
- ✅ Prediction models
- ✅ Analytics endpoints
- ✅ API discovery system
- ✅ CORS enabled for frontend

### Frontend Features
- ✅ Modern responsive web interface
- ✅ Interactive charts and visualizations
- ✅ Real-time market data display
- ✅ News sentiment analysis
- ✅ Portfolio management
- ✅ Analytics dashboard
- ✅ Mobile-friendly design

### Installed Dependencies
- ✅ FastAPI & Uvicorn (Web framework & server)
- ✅ SQLAlchemy (Database ORM)
- ✅ Pandas & NumPy (Data processing)
- ✅ Transformers & Torch (AI/ML models)
- ✅ NLTK & spaCy (Natural language processing)
- ✅ BeautifulSoup & Scrapy (Web scraping)
- ✅ YFinance & NSEPy (Financial data)
- ✅ Authentication libraries (JWT, passlib)
- ✅ All required dependencies

## 🔧 Development Setup

### Environment
- Python 3.12.2 ✅
- Virtual environment ready ✅
- All packages installed ✅
- Database initialized ✅
- NLP models downloaded ✅

### Project Structure
```
finpulse-india/
├── backend/              # FastAPI backend
│   ├── api/             # API endpoints
│   ├── models/          # Database models
│   ├── services/        # Business logic
│   ├── utils/           # Utilities
│   └── main.py          # Application entry point
├── frontend/            # Web interface
│   ├── index.html       # Main HTML file
│   ├── styles.css       # Styling
│   ├── app.js          # JavaScript functionality
│   └── server.py        # Development server
├── data/               # Data storage
├── models/             # ML models
├── logs/               # Application logs
└── scripts/            # Utility scripts
```

## 🎯 Features Overview

### Dashboard
- Market status indicators
- NIFTY 50 & SENSEX real-time data
- Volume charts
- Quick statistics

### Market Analysis
- Stock performance tracking
- Technical indicators
- Market trends
- Sector analysis

### News & Sentiment
- Financial news aggregation
- Sentiment analysis
- Market impact assessment
- Real-time updates

### AI Predictions
- Price prediction models
- Market trend forecasting
- Risk analysis
- Trading signals

### Portfolio Management
- Portfolio tracking
- Performance analytics
- Asset allocation
- P&L calculations

## 🚨 Important Notes

1. **First Time Setup**: The initial load might take a few moments as the system initializes the database and loads ML models.

2. **Internet Connection**: Required for fetching real-time market data and news.

3. **Port Conflicts**: If you get port conflicts:
   - Backend: Change port in startup command (default: 8000)
   - Frontend: Edit `server.py` to use a different port (default: 3000)

4. **Development Mode**: Both servers run in development mode with auto-reload enabled.

## 🛡 Security

- JWT-based authentication
- Password hashing with bcrypt
- CORS configured for development
- Environment variables for sensitive data

## 📝 Logs

Application logs are stored in the `logs/` directory:
- `app.log`: General application logs
- `error.log`: Error logs
- `requests.log`: API request logs

## 🔄 Updates & Maintenance

To update dependencies:
```bash
pip install --upgrade -r requirements.txt
```

To reset database:
```bash
python -c "from backend.database import engine; from backend.models import models; models.Base.metadata.drop_all(bind=engine); models.Base.metadata.create_all(bind=engine)"
```

## 🆘 Troubleshooting

### Backend Won't Start
1. Check if port 8000 is available
2. Verify all dependencies are installed
3. Check `logs/error.log` for details

### Frontend Won't Load
1. Check if port 3000 is available
2. Verify backend is running
3. Check browser console for errors

### Database Issues
1. Delete `finpulse.db` and restart to recreate
2. Check file permissions
3. Verify SQLite is working

## 🎉 You're All Set!

Your FinPulse India application is fully configured and ready to use. The system includes:

- Complete financial data analysis platform
- Real-time market monitoring
- AI-powered predictions
- Modern web interface
- Comprehensive API documentation

Happy trading and analysis! 📈📊

---

For support or questions, check the logs or review the API documentation at `/docs`.
