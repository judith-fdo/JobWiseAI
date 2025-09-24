# Installation Guide for Local Development

## Backend Setup

1. Create a Python virtual environment:
```bash
cd backend
python -m venv venv
```

2. Activate the virtual environment:
   - Windows:
   ```bash
   .\venv\Scripts\activate
   ```
   - Linux/macOS:
   ```bash
   source venv/bin/activate
   ```

3. Install required packages:
```bash
pip install -r requirements.txt
```

4. Install spaCy model:
```bash
python -m spacy download en_core_web_sm
```

5. Start the FastAPI server:
```bash
python -m uvicorn app.main:app --reload --port 8080
```

## Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Install axios (for API requests) if not already in package.json:
```bash
npm install axios
```

4. Start the React development server:
```bash
npm start
```

## MongoDB Setup

1. Install MongoDB locally or use MongoDB Atlas cloud service.

2. Update the connection string in `backend/app/database/mongodb.py` if needed.

## Creating Required Directories

Make sure these directories exist:
```bash
mkdir -p data/raw/cv_uploads
mkdir -p data/processed
```