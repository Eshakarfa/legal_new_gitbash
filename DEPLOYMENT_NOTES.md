# Deployment Notes - Preview Environment

## 🌐 Preview Environment Configuration

**Application URL**: https://legalnexus-3.preview.emergentagent.com

### Important: Backend URL Configuration

For the preview environment, the frontend must use the **same domain** for backend API calls, not `localhost:8001`.

#### Correct Configuration

**Frontend .env** (`/app/frontend/.env`):
```
VITE_BACKEND_URL=https://legalnexus-3.preview.emergentagent.com
```

#### Why This Is Important

When accessing the app via the preview URL, the browser cannot reach `localhost:8001` because:
- `localhost` refers to the user's local machine, not the server
- The backend is mapped through Kubernetes ingress to the preview domain
- All API routes with `/api` prefix are automatically routed to the backend (port 8001)

### API Routing

The Kubernetes ingress automatically routes requests:
- `https://legalnexus-3.preview.emergentagent.com/` → Frontend (port 3000)
- `https://legalnexus-3.preview.emergentagent.com/api/*` → Backend (port 8001)

### Testing API Access

```bash
# Health check
curl https://legalnexus-3.preview.emergentagent.com/api/health

# Search test
curl -X POST "https://legalnexus-3.preview.emergentagent.com/api/search/keyword" \
  -H "Content-Type: application/json" \
  -d '{"query": "Article 21", "page": 1, "page_size": 3}'

# System status
curl https://legalnexus-3.preview.emergentagent.com/api/status
```

---

## 🔧 Common Issues and Fixes

### Issue 1: "ERR_CONNECTION_REFUSED" in Browser Console

**Symptom**: 
```
POST http://localhost:8001/api/search/keyword net::ERR_CONNECTION_REFUSED
Network Error
```

**Cause**: Frontend is trying to connect to `localhost:8001` instead of the preview domain

**Fix**:
1. Update `/app/frontend/.env`:
   ```
   VITE_BACKEND_URL=https://legalnexus-3.preview.emergentagent.com
   ```
2. Restart frontend:
   ```bash
   sudo supervisorctl restart frontend
   ```

### Issue 2: "Blocked request" 403 Error

**Symptom**:
```
This host ("legalnexus-3.preview.emergentagent.com") is not allowed.
```

**Cause**: Vite's `allowedHosts` doesn't include the preview domain

**Fix**:
1. Update `/app/frontend/vite.config.js`:
   ```javascript
   server: {
     allowedHosts: [
       'legalnexus-3.preview.emergentagent.com',
       '.preview.emergentagent.com',
       'localhost',
       '127.0.0.1'
     ]
   }
   ```
2. Restart frontend:
   ```bash
   sudo supervisorctl restart frontend
   ```

### Issue 3: Backend Not Starting

**Check backend logs**:
```bash
tail -f /var/log/supervisor/backend.err.log
tail -f /var/log/supervisor/backend.out.log
```

**Common causes**:
- Missing Python dependencies
- Elasticsearch not running
- MongoDB not connected
- Missing environment variables

**Fix**:
```bash
# Install dependencies
cd /app/backend && pip install -r requirements.txt

# Restart backend
sudo supervisorctl restart backend

# Check status
sudo supervisorctl status
```

---

## 📝 Environment Variables

### Backend (.env)
Located at: `/app/backend/.env`

```env
# MongoDB (auto-populated from environment)
MONGO_URL=mongodb://localhost:27017

# API Keys
GEMINI_API_KEY=your_gemini_api_key_here
INDIANKANOON_API_TOKEN=be031c34e3992ecac3c2bac35620739a253e2e8b

# Elasticsearch
ELASTICSEARCH_URL=http://localhost:9200

# Database
MONGODB_DATABASE=supreme_court_legal_db
```

### Frontend (.env)
Located at: `/app/frontend/.env`

**For Preview Environment**:
```env
VITE_BACKEND_URL=https://legalnexus-3.preview.emergentagent.com
```

**For Local Development**:
```env
VITE_BACKEND_URL=http://localhost:8001
```

---

## 🚀 Service Management

### Check Service Status
```bash
sudo supervisorctl status
```

Expected output:
```
backend      RUNNING   pid 668, uptime 0:20:00
frontend     RUNNING   pid 1064, uptime 0:15:00
mongodb      RUNNING   pid 671, uptime 0:20:00
```

### Restart Services
```bash
# Restart all services
sudo supervisorctl restart all

# Restart individual services
sudo supervisorctl restart backend
sudo supervisorctl restart frontend

# Stop/start services
sudo supervisorctl stop backend
sudo supervisorctl start backend
```

### View Logs
```bash
# Backend logs
tail -f /var/log/supervisor/backend.out.log
tail -f /var/log/supervisor/backend.err.log

# Frontend logs
tail -f /var/log/supervisor/frontend.out.log
tail -f /var/log/supervisor/frontend.err.log

# Elasticsearch logs
tail -f /opt/elasticsearch/logs/legal-research-cluster.log

# MongoDB logs
tail -f /var/log/mongodb.out.log
```

---

## ✅ Verification Checklist

After deployment, verify the following:

### 1. Services Running
```bash
sudo supervisorctl status
# All services should show RUNNING
```

### 2. API Health
```bash
curl https://legalnexus-3.preview.emergentagent.com/api/health
# Should return: {"status":"healthy","message":"Legal Research Assistant API is running","version":"1.0.0"}
```

### 3. Database Status
```bash
curl https://legalnexus-3.preview.emergentagent.com/api/status
# Should show all databases connected with document counts
```

### 4. Frontend Accessible
Open browser: https://legalnexus-3.preview.emergentagent.com
- Should load without errors
- No 403 blocked host error
- No console errors about localhost:8001

### 5. Search Functionality
- Try keyword search: "Article 21"
- Should return results without network errors
- Check browser console for any errors

### 6. Elasticsearch Running
```bash
curl http://localhost:9200
# Should return cluster info
```

---

## 🔄 Deployment Workflow

### Initial Setup
1. Install dependencies (Python, Node.js, Elasticsearch)
2. Create .env files with correct URLs
3. Configure Elasticsearch (disable security for dev)
4. Load data into databases
5. Start all services

### After Code Changes

**Backend changes**:
```bash
cd /app/backend
pip install -r requirements.txt  # if dependencies changed
sudo supervisorctl restart backend
```

**Frontend changes**:
```bash
cd /app/frontend
yarn install  # if dependencies changed
sudo supervisorctl restart frontend
```

**Configuration changes**:
- If .env changed: Restart respective service
- If vite.config.js changed: Restart frontend
- If config.py changed: Restart backend

---

## 🛡️ Security Considerations

### Current Configuration (Development)

⚠️ **Not for production use**

- Elasticsearch security disabled
- CORS allows all origins
- API keys in .env files
- No authentication on API endpoints

### For Production

Would need:
1. Enable Elasticsearch X-Pack security
2. Restrict CORS to specific domains
3. Use secrets management (not .env files)
4. Implement API authentication (JWT, OAuth)
5. Enable HTTPS everywhere
6. Set up rate limiting
7. Configure firewall rules
8. Enable audit logging

---

## 📊 Database Information

### MongoDB
- **Host**: localhost:27017
- **Database**: supreme_court_legal_db
- **Collections**:
  - `cases` (500 documents)
  - `constitution` (442 documents)

### Elasticsearch
- **URL**: http://localhost:9200
- **Cluster**: legal-research-cluster
- **Index**: cases_index (500 documents)
- **Version**: 8.11.0 ARM64

### FAISS Vector DB
- **Path**: /app/backend/faiss_index
- **Vectors**: 500 embeddings
- **Dimensions**: 768 (law-ai/InLegalBERT)

---

## 🆘 Troubleshooting Commands

### Quick Health Check
```bash
# All-in-one status check
echo "=== Services ===" && sudo supervisorctl status && \
echo -e "\n=== Backend Health ===" && curl -s https://legalnexus-3.preview.emergentagent.com/api/health && \
echo -e "\n=== Database Status ===" && curl -s https://legalnexus-3.preview.emergentagent.com/api/status | jq && \
echo -e "\n=== Elasticsearch ===" && curl -s http://localhost:9200 | jq -r '.version.number'
```

### Reset and Restart
```bash
# Stop all services
sudo supervisorctl stop all

# Wait a moment
sleep 2

# Start all services
sudo supervisorctl start all

# Check status
sudo supervisorctl status
```

### Check Port Usage
```bash
# Check if ports are in use
sudo lsof -i :3000  # Frontend
sudo lsof -i :8001  # Backend
sudo lsof -i :9200  # Elasticsearch
sudo lsof -i :27017 # MongoDB
```

---

## 📞 Support Resources

- **API Documentation**: https://legalnexus-3.preview.emergentagent.com/docs
- **Backend Health**: https://legalnexus-3.preview.emergentagent.com/api/health
- **System Status**: https://legalnexus-3.preview.emergentagent.com/api/status
- **Setup Guide**: /app/README.md
- **Setup Status**: /app/SETUP_STATUS.md

---

**Last Updated**: November 19, 2024
**Environment**: Preview (Development)
**Status**: ✅ Operational
