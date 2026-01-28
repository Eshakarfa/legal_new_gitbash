# Legal Research Assistant - Supreme Court of India

An AI-powered legal research platform for searching and analyzing Supreme Court of India judgments with semantic search, RAG-based chat, and comprehensive case metadata.

## 🏗️ Architecture

- **Backend**: FastAPI (Python 3.11)
- **Frontend**: React 18 + Vite + Tailwind CSS
- **Databases**:
  - MongoDB - Case metadata and Constitution articles
  - Elasticsearch 8.11 - Full-text search and keyword indexing
  - FAISS - Vector database for semantic similarity search
- **AI Integration**: Google Gemini API for RAG-based chat
- **External API**: Indian Kanoon API for case law data

---

## 📋 Prerequisites

### Common Requirements
- Python 3.11+
- Node.js 18+ and Yarn
- MongoDB 7.0+
- Elasticsearch 8.11
- 4GB+ RAM (for ML models and Elasticsearch)

### API Keys
- **Gemini API Key**: For AI-powered chat features
- **Indian Kanoon API Token**: For fetching case law data

---

## 🚀 Installation Guide

### For Linux (Debian/Ubuntu)

#### 1. Install System Dependencies

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python 3.11 and pip
sudo apt install python3.11 python3-pip python3.11-venv -y

# Install Node.js 18+ and Yarn
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt install nodejs -y
npm install -g yarn

# Install MongoDB
wget -qO - https://www.mongodb.org/static/pgp/server-7.0.asc | sudo apt-key add -
echo "deb [ arch=amd64,arm64 ] https://repo.mongodb.org/apt/ubuntu jammy/mongodb-org/7.0 multiverse" | sudo tee /etc/apt/sources.list.d/mongodb-org-7.0.list
sudo apt update
sudo apt install mongodb-org -y
sudo systemctl start mongod
sudo systemctl enable mongod
```

#### 2. Install Elasticsearch (ARM64/x86_64)

```bash
# For ARM64 (aarch64)
cd /tmp
wget https://artifacts.elastic.co/downloads/elasticsearch/elasticsearch-8.11.0-linux-aarch64.tar.gz
tar -xzf elasticsearch-8.11.0-linux-aarch64.tar.gz
sudo mv elasticsearch-8.11.0 /opt/elasticsearch

# For x86_64
cd /tmp
wget https://artifacts.elastic.co/downloads/elasticsearch/elasticsearch-8.11.0-linux-x86_64.tar.gz
tar -xzf elasticsearch-8.11.0-linux-x86_64.tar.gz
sudo mv elasticsearch-8.11.0 /opt/elasticsearch

# Create elasticsearch user and set permissions
sudo useradd -r -s /bin/false elasticsearch
sudo chown -R elasticsearch:elasticsearch /opt/elasticsearch
sudo mkdir -p /opt/elasticsearch/data /opt/elasticsearch/logs
sudo chown -R elasticsearch:elasticsearch /opt/elasticsearch/data /opt/elasticsearch/logs
```

#### 3. Configure Elasticsearch

```bash
# Edit configuration to disable security for development
sudo tee /opt/elasticsearch/config/elasticsearch.yml << EOF
cluster.name: legal-research-cluster
node.name: node-1
path.data: /opt/elasticsearch/data
path.logs: /opt/elasticsearch/logs
network.host: 127.0.0.1
http.port: 9200
xpack.security.enabled: false
xpack.security.enrollment.enabled: false
xpack.security.http.ssl.enabled: false
xpack.security.transport.ssl.enabled: false
EOF
```

#### 4. Install Project Dependencies

```bash
# Clone the repository
cd /app

# Install Python dependencies
cd /app/backend
pip3 install -r requirements.txt

# Install Node.js dependencies
cd /app/frontend
yarn install
```

#### 5. Configure Environment Variables

Create `/app/backend/.env`:
```bash
cat > /app/backend/.env << EOF
# MongoDB Configuration (auto-populated from environment)
MONGO_URL=mongodb://localhost:27017

# Gemini API Key
GEMINI_API_KEY=your_gemini_api_key_here

# Indian Kanoon API Token
INDIANKANOON_API_TOKEN=your_indian_kanoon_token_here

# Elasticsearch
ELASTICSEARCH_URL=http://localhost:9200

# Application Settings
MONGODB_DATABASE=supreme_court_legal_db
EOF
```

Create `/app/frontend/.env`:
```bash
cat > /app/frontend/.env << EOF
VITE_BACKEND_URL=http://localhost:8001
EOF
```

---

### For Windows

#### 1. Install System Dependencies

**Python 3.11:**
- Download from [python.org](https://www.python.org/downloads/)
- During installation, check "Add Python to PATH"

**Node.js and Yarn:**
```powershell
# Download Node.js from https://nodejs.org/
# After installation:
npm install -g yarn
```

**MongoDB:**
- Download MongoDB Community Edition from [mongodb.com](https://www.mongodb.com/try/download/community)
- Install as Windows Service
- Start MongoDB service: `net start MongoDB`

#### 2. Install Elasticsearch

```powershell
# Download Elasticsearch 8.11.0 for Windows
# From https://www.elastic.co/downloads/elasticsearch
Invoke-WebRequest -Uri "https://artifacts.elastic.co/downloads/elasticsearch/elasticsearch-8.11.0-windows-x86_64.zip" -OutFile "elasticsearch-8.11.0.zip"
Expand-Archive -Path "elasticsearch-8.11.0.zip" -DestinationPath "C:\elasticsearch"
```

**Configure Elasticsearch** (`C:\elasticsearch\config\elasticsearch.yml`):
```yaml
cluster.name: legal-research-cluster
node.name: node-1
network.host: 127.0.0.1
http.port: 9200
xpack.security.enabled: false
xpack.security.enrollment.enabled: false
xpack.security.http.ssl.enabled: false
xpack.security.transport.ssl.enabled: false
```

#### 3. Install Project Dependencies

```powershell
# Navigate to project
cd C:\path\to\project

# Install Python dependencies
cd backend
pip install -r requirements.txt

# Install Node.js dependencies
cd ..\frontend
yarn install
```

#### 4. Configure Environment Variables

Create `backend\.env`:
```
MONGO_URL=mongodb://localhost:27017
GEMINI_API_KEY=your_gemini_api_key_here
INDIANKANOON_API_TOKEN=your_indian_kanoon_token_here
ELASTICSEARCH_URL=http://localhost:9200
MONGODB_DATABASE=supreme_court_legal_db
```

Create `frontend\.env`:
```
VITE_BACKEND_URL=http://localhost:8001
```

---

## 🗄️ Database Setup & Population

### Start All Services

**Linux:**
```bash
# Start MongoDB (if not running)
sudo systemctl start mongod

# Start Elasticsearch
sudo -u elasticsearch /opt/elasticsearch/bin/elasticsearch -d

# Verify Elasticsearch is running
curl http://localhost:9200
```

**Windows:**
```powershell
# Start MongoDB
net start MongoDB

# Start Elasticsearch
cd C:\elasticsearch\bin
.\elasticsearch.bat

# In a new terminal, verify:
curl http://localhost:9200
```

### Load Data into Databases

**Important**: Data must be loaded in the following order:
1. Cases → MongoDB & Elasticsearch
2. Constitution → MongoDB
3. Embeddings → FAISS (requires cases in MongoDB)

**Linux:**
```bash
cd /app/backend

# Load Supreme Court cases into MongoDB and Elasticsearch
python3 scripts/load_cases.py

# Load Constitution articles into MongoDB
python3 scripts/load_constitution.py

# Load embeddings into FAISS Vector DB
python3 scripts/load_embeddings.py

# Verify all databases are populated
python3 scripts/verify_setup.py
```

**Windows:**
```powershell
cd backend

# Load Supreme Court cases
python scripts\load_cases.py

# Load Constitution articles
python scripts\load_constitution.py

# Load embeddings
python scripts\load_embeddings.py

# Verify setup
python scripts\verify_setup.py
```

### Expected Data Counts
- **Cases**: 500 Supreme Court judgments
- **Constitution**: 400+ articles
- **Embeddings**: 500 vectors

---

## ▶️ Running the Application

### Linux

**Terminal 1 - Backend:**
```bash
cd /app/backend
python3 -m uvicorn main:app --reload --host 0.0.0.0 --port 8001
```

**Terminal 2 - Frontend:**
```bash
cd /app/frontend
yarn dev
```

### Windows

**Terminal 1 - Backend:**
```powershell
cd backend
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8001
```

**Terminal 2 - Frontend:**
```powershell
cd frontend
yarn dev
```

### Access the Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8001
- **API Docs**: http://localhost:8001/docs
- **Health Check**: http://localhost:8001/api/health

---

## 🧪 Testing the Setup

### Check Database Status
```bash
# MongoDB
curl http://localhost:8001/api/mongodb/cases/count
curl http://localhost:8001/api/constitution/count

# Elasticsearch
curl http://localhost:8001/api/elasticsearch/count

# FAISS Vector DB
curl http://localhost:8001/api/embeddings/count

# Overall status
curl http://localhost:8001/api/status
```

### Test Search Functionality
```bash
# Keyword search
curl "http://localhost:8001/api/test-search?query=Article%2021"

# Get specific case
curl http://localhost:8001/api/cases/SC_2017_4161
```

---

## 📁 Project Structure

```
/app
├── backend/
│   ├── api/                    # API endpoints (search, cases, chat)
│   ├── models/                 # Pydantic models
│   ├── repositories/           # Database repositories
│   ├── services/               # Business logic services
│   ├── scripts/                # Data loading scripts
│   ├── utils/                  # Utility functions
│   ├── config.py               # Configuration
│   ├── main.py                 # FastAPI application
│   ├── requirements.txt        # Python dependencies
│   └── .env                    # Environment variables
│
├── frontend/
│   ├── src/
│   │   ├── components/         # React components
│   │   ├── pages/              # Page components
│   │   ├── routes/             # Router configuration
│   │   ├── services/           # API service layer
│   │   ├── App.jsx             # Main app component
│   │   └── main.jsx            # Entry point
│   ├── package.json            # Node.js dependencies
│   ├── vite.config.js          # Vite configuration
│   └── .env                    # Environment variables
│
└── data/
    ├── supreme_court_cases.csv      # Case metadata
    ├── constitution_articles.csv    # Constitution data
    └── case_embeddings.csv          # Pre-computed embeddings
```

---

## 🔧 Troubleshooting

### Elasticsearch Issues

**Permission Denied:**
```bash
# Linux
sudo chown -R elasticsearch:elasticsearch /opt/elasticsearch
```

**Out of Memory:**
```bash
# Edit elasticsearch config or set Java heap size
export ES_JAVA_OPTS="-Xms512m -Xmx512m"
```

### MongoDB Connection Issues

**Linux:**
```bash
sudo systemctl status mongod
sudo systemctl restart mongod
```

**Windows:**
```powershell
net start MongoDB
```

### Port Already in Use

**Linux:**
```bash
# Find process using port
sudo lsof -i :8001
sudo lsof -i :3000

# Kill process
sudo kill -9 <PID>
```

**Windows:**
```powershell
# Find process
netstat -ano | findstr :8001
netstat -ano | findstr :3000

# Kill process
taskkill /PID <PID> /F
```

### Frontend 403 Blocked Host Error

Edit `frontend/vite.config.js` and add your domain to `allowedHosts`:
```javascript
server: {
  allowedHosts: [
    'your-domain.com',
    'localhost',
    '127.0.0.1'
  ]
}
```

---

## 🎯 Features

- **Semantic Search**: AI-powered similarity search using law-ai/InLegalBERT embeddings
- **Keyword Search**: Full-text search with Elasticsearch
- **Case Details**: Comprehensive case metadata, citations, and summaries
- **Constitution Browser**: Search and explore Indian Constitution articles
- **RAG Chat**: AI assistant powered by Google Gemini for legal queries
- **Advanced Filters**: Filter by year, category, case type, outcome

---

## 📝 API Endpoints

### Health & Status
- `GET /api/health` - Health check
- `GET /api/status` - Overall system status

### Search
- `GET /api/search/keyword` - Keyword search
- `GET /api/search/semantic` - Semantic similarity search
- `GET /api/search/hybrid` - Combined search

### Cases
- `GET /api/cases/{case_id}` - Get case details
- `GET /api/cases/similar/{case_id}` - Find similar cases

### Chat
- `POST /api/chat` - RAG-based legal assistant

### Constitution
- `GET /api/constitution/search` - Search Constitution articles

---

## 🔑 Environment Variables

### Backend (.env)
```
MONGO_URL=mongodb://localhost:27017
MONGODB_DATABASE=supreme_court_legal_db
ELASTICSEARCH_URL=http://localhost:9200
GEMINI_API_KEY=your_gemini_api_key
INDIANKANOON_API_TOKEN=your_token
```

### Frontend (.env)
```
VITE_BACKEND_URL=http://localhost:8001
```

---

## 📊 System Requirements

### Minimum
- CPU: 2 cores
- RAM: 4GB
- Storage: 10GB
- Internet: For API calls and model downloads

### Recommended
- CPU: 4+ cores
- RAM: 8GB+
- Storage: 20GB SSD
- Internet: Stable connection for AI features

---

## 📄 License

This project is for educational and research purposes.

---

## 🤝 Support

For issues and questions:
- Check the troubleshooting section
- Review API documentation at `/docs`
- Verify database status with `/api/status`

---

## 🎓 Data Sources

- Supreme Court of India cases via Indian Kanoon API
- Constitution of India (official text)
- law-ai/InLegalBERT embeddings for semantic search

---

**Built with ❤️ for legal research and AI-powered analysis**
