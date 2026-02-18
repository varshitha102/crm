# College CRM Backend API (Flask)

Backend API for the College CRM Parent Inquiry Management System, built with Flask.

## Features

- RESTful API architecture
- JWT authentication with flask-jwt-extended
- MongoDB database with PyMongo
- Input validation and sanitization
- Rate limiting for security
- CSV export functionality
- Comprehensive error handling

## Tech Stack

- Python 3.11+
- Flask 3.0+
- PyMongo (MongoDB driver)
- Flask-JWT-Extended (Authentication)
- Flask-Limiter (Rate limiting)
- Flask-CORS (Cross-origin requests)
- bcrypt (Password hashing)
- email-validator (Email validation)
- Gunicorn (WSGI server)

## Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Create environment file
cp .env.example .env

# Edit .env with your configuration
```

## Environment Variables

```env
# Database
MONGODB_URI=mongodb+srv://username:password@cluster.mongodb.net/college-crm

# JWT Configuration
JWT_SECRET_KEY=your-super-secret-jwt-key
JWT_ACCESS_TOKEN_EXPIRES=30

# Flask Configuration
FLASK_ENV=production
FLASK_DEBUG=False
PORT=5000

# Frontend URL (for CORS)
FRONTEND_URL=http://localhost:5173

# Admin Registration (set to true only for initial setup)
ALLOW_REGISTRATION=false
ADMIN_SECRET_KEY=your-admin-secret-key

# Rate Limiting
RATELIMIT_STORAGE_URI=memory://
```

## Running the Server

### Development Mode

```bash
python run.py
```

### Production Mode (with Gunicorn)

```bash
gunicorn wsgi:app --bind 0.0.0.0:5000 --workers 4 --threads 2
```

## Project Structure

```
backend/
├── app/
│   ├── __init__.py          # Flask app factory
│   ├── models/              # Database models
│   │   ├── __init__.py
│   │   ├── user.py          # User model
│   │   └── inquiry.py       # Inquiry model
│   ├── routes/              # API routes
│   │   ├── __init__.py
│   │   ├── auth.py          # Authentication routes
│   │   ├── inquiries.py     # Inquiry routes
│   │   └── stats.py         # Statistics routes
│   └── utils/               # Utility functions
│       ├── __init__.py
│       ├── db.py            # Database connection
│       └── validators.py    # Input validation
├── run.py                   # Development entry point
├── wsgi.py                  # Production WSGI entry
├── requirements.txt         # Python dependencies
├── render.yaml              # Render deployment config
└── .env.example             # Environment variables template
```

## API Endpoints

### Authentication

#### POST /api/auth/login
Login with username and password.

**Request:**
```json
{
  "username": "admin",
  "password": "yourpassword"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Login successful",
  "data": {
    "token": "eyJhbGciOiJIUzI1NiIs...",
    "user": {
      "id": "...",
      "username": "admin",
      "email": "admin@college.edu",
      "role": "admin"
    }
  }
}
```

#### POST /api/auth/register
Register new user (when enabled).

**Request:**
```json
{
  "username": "admin",
  "email": "admin@college.edu",
  "password": "yourpassword",
  "secretKey": "your-admin-secret-key"
}
```

#### GET /api/auth/me
Get current user info (requires JWT).

**Headers:**
```
Authorization: Bearer <token>
```

### Inquiries

#### POST /api/inquiries
Create a new inquiry (public, rate limited: 5/hour).

**Request:**
```json
{
  "parentName": "John Doe",
  "parentEmail": "john@example.com",
  "parentPhone": "+1234567890",
  "studentName": "Jane Doe",
  "currentGrade": "10th",
  "interestedProgram": "Science",
  "inquiryType": "Admission",
  "message": "I would like to know more about the admission process."
}
```

#### GET /api/inquiries
Get all inquiries (admin only).

**Query Parameters:**
- `status` - Filter by status (pending, contacted, resolved)
- `search` - Search by name or email
- `page` - Page number (default: 1)
- `limit` - Items per page (default: 10)
- `sortBy` - Sort field (default: createdAt)
- `order` - Sort order (asc, desc)

**Headers:**
```
Authorization: Bearer <token>
```

#### GET /api/inquiries/<id>
Get a single inquiry by ID.

#### PUT /api/inquiries/<id>
Update inquiry status and notes.

**Request:**
```json
{
  "status": "contacted",
  "adminNotes": "Called parent, discussed admission process."
}
```

#### DELETE /api/inquiries/<id>
Delete an inquiry.

#### GET /api/inquiries/export/csv
Export inquiries to CSV.

### Statistics

#### GET /api/stats
Get detailed statistics (admin only).

**Response:**
```json
{
  "success": true,
  "data": {
    "overview": {
      "total": 150,
      "pending": 30,
      "contacted": 50,
      "resolved": 70,
      "recent": 15,
      "averageResolutionTime": 2.5
    },
    "byType": [...],
    "byProgram": [...],
    "dailyTrend": [...]
  }
}
```

#### GET /api/stats/public
Get public statistics.

### Health Check

#### GET /api/health
Check server health status.

## Database Models

### Inquiry Collection

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| parentName | String | Yes | Parent/Guardian name |
| parentEmail | String | Yes | Parent email address |
| parentPhone | String | Yes | Parent phone number |
| studentName | String | Yes | Student name |
| currentGrade | String | Yes | Current grade level |
| interestedProgram | String | Yes | Program of interest |
| inquiryType | String | Yes | Type of inquiry |
| message | String | Yes | Inquiry message |
| status | String | No | Inquiry status (default: pending) |
| adminNotes | String | No | Admin notes |
| createdAt | DateTime | Auto | Creation timestamp |
| updatedAt | DateTime | Auto | Update timestamp |

### User Collection

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| username | String | Yes | Unique username |
| email | String | Yes | Unique email |
| password | String | Yes | Hashed password |
| role | String | No | User role (default: admin) |
| lastLogin | DateTime | No | Last login timestamp |
| isActive | Boolean | No | Account status |

## Rate Limiting

- General API: 100 requests per 15 minutes per IP
- Inquiry submission: 5 submissions per hour per IP

## Security

- All passwords are hashed using bcrypt
- JWT tokens expire after 30 days (configurable)
- CORS is configured to allow only the frontend URL
- Input validation on all endpoints
- Rate limiting to prevent abuse

## Deployment

### Render

1. Create a new Web Service on Render
2. Connect your GitHub repository
3. Use the included `render.yaml` for configuration
4. Set environment variables in Render dashboard:
   - `MONGODB_URI` - Your MongoDB Atlas connection string
   - `JWT_SECRET_KEY` - Random secret key
   - `FRONTEND_URL` - Your frontend URL

### Manual Deployment

```bash
# Set environment variables
export FLASK_ENV=production
export PORT=10000
export MONGODB_URI=your-mongodb-uri
export JWT_SECRET_KEY=your-jwt-secret
export FRONTEND_URL=your-frontend-url

# Install dependencies
pip install -r requirements.txt

# Start with Gunicorn
gunicorn wsgi:app --bind 0.0.0.0:10000 --workers 4
```

## Creating an Admin User

1. Temporarily enable registration in `.env`:
```env
ALLOW_REGISTRATION=true
```

2. Send a POST request to register:
```bash
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin",
    "email": "admin@college.edu",
    "password": "yourpassword"
  }'
```

3. Disable registration after creating the user:
```env
ALLOW_REGISTRATION=false
```

## License

MIT
