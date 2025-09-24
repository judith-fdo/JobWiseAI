

# JobWiseAI

JobWiseAI is an AI-powered assistant that helps users improve their CVs for specific job positions, recommends currently available jobs that match their profile, and suggests further job sites to explore. The system analyzes uploaded CVs, identifies missing qualifications for a given job/company, and provides actionable feedback.

## 🎨 Modern Interface

### Cyber-Inspired Design
- **Dark Theme**: Professional cyber-inspired interface with dominant black backgrounds (#000000, #121212)
- **Neon Accents**: Bright neon blue highlights (#00BFFF, #1E90FF, #00FFFF) for visual emphasis
- **Seamless Navigation**: Integrated sidebar and header with matching 100px heights for perfect alignment
- **Modern UX**: Material-UI components with custom cyber theme overrides and gradient backgrounds

### ChatCV Interface Features
- **Interactive Chat**: Real-time CV processing through intuitive conversational interface
- **Dynamic Navigation**: Contextual headers with JobWiseAI branding and dynamic chat indicators
- **Professional Styling**: Cyber-themed Material-UI components with neon blue accents and smooth transitions
- **Responsive Design**: Optimized layout that maintains visual cohesion across different screen sizes

## 🌟 Core Features
- **Privacy-First CV Processing**: In-memory analysis without permanent file storage
- **AI-Powered Analysis**: Advanced NLP using spaCy for skill identification and text extraction
- **Vector Similarity Matching**: FAISS-based embeddings for intelligent CV and job matching
- **Real-time Feedback**: Immediate processing and insights without upload delays
- **Career Intelligence**: Find similar profiles and identify skill gaps for career advancement
- **Job Recommendations**: Semantic search for personalized job matching
- **Multi-agent Workflows**: Advanced reasoning through LangGraph agent orchestration

## 🚀 Technology Stack
- **Backend:** FastAPI, LangChain, LangGraph, LangSmith, RAG, FAISS, MongoDB
- **Frontend:** React.js with Material UI
- **Resume Parsing:** spaCy, pdfminer.six, docx2txt
- **Job Scraping:** Scrapy, BeautifulSoup
- **Vector Storage:** FAISS for CV embeddings and similarity search
- **Database:** MongoDB for session metadata
- **Testing:** Pytest (backend), Jest (frontend)
- **Deployment:** Docker, CI/CD (GitHub Actions, etc.)

## Getting Started

### Prerequisites
- Python 3.8+ 
- Node.js 14+
- MongoDB (local installation or cloud service)

### Backend Setup

1. Clone the repository:
```bash
git clone https://github.com/yourusername/jobwiseai.git
cd jobwiseai
```

2. Create a virtual environment and install dependencies:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r backend/requirements.txt
```

3. Download required NLP models:
```bash
python -m spacy download en_core_web_sm
```

4. Run the backend server:
```bash
cd backend
uvicorn app.main:app --reload
```

The API will be available at http://localhost:8000. You can access the API documentation at http://localhost:8000/docs.

### Frontend Setup

1. Install dependencies:
```bash
cd frontend
npm install
```

2. Start the development server:
```bash
npm start
```

The frontend will be available at http://localhost:3000.

## 💻 Frontend Architecture

### ChatCV Interface Component
The main interface (`frontend/src/components/ChatCVInterface.js`) features:

**Cyber Theme Implementation:**
- Custom Material-UI theme with dominant black backgrounds (#000000, #121212)
- Neon blue accent colors (#00BFFF, #1E90FF, #00FFFF) for highlights and interactive elements
- Gradient backgrounds for visual depth and modern aesthetic
- Professional cyber styling with subtle glow effects

**Layout Structure:**
- **Sidebar (100px height)**: JobWiseAI logo (90px) transitioning to text-based branding
- **Main Header (100px height)**: Dynamic chat indicators with seamless height alignment
- **Chat Interface**: Real-time CV processing with Material-UI components
- **Responsive Design**: Consistent cyber aesthetic across all screen sizes

**Key Features:**
- Seamless navigation between sidebar and main content areas
- Dynamic header content based on chat context and user interactions
- Professional cyber-inspired styling that maintains usability and accessibility
- Material-UI component overrides for consistent theming throughout the application

### Component Structure
```
frontend/src/
├── components/
│   ├── ChatCVInterface.js    # Main cyber-themed interface
│   ├── CVProcessor.js        # CV upload and processing
│   └── CVUpload.js          # File upload component
├── pages/                   # Additional page components
└── services/               # Frontend service integrations
```

## CV Processing Feature

JobWiseAI includes an in-memory CV processing feature with FAISS vector storage:

1. Users can upload CV files (PDF, DOCX) for temporary processing
2. The files are processed in-memory without permanent storage
3. CV text is extracted and analyzed to identify skills and experience
4. CV embeddings are generated and stored in FAISS for similarity matching
5. Session metadata is stored in MongoDB for tracking purposes

### API Endpoints

- `POST /api/cv-process/process` - Upload and process a CV file
- `GET /api/cv-process/similar/{cv_id}` - Find similar CVs based on embeddings
- `POST /api/cv-process/search` - Search CVs by skills or keywords
- `GET /api/cv-process/stats` - Get processing statistics

### Testing the CV Processing

You can test the CV processing feature using the provided test script:

```bash
python scripts/test_cv_processing.py
```

## Project Structure
```
.
├── backend/              # FastAPI backend
│   ├── app/              # Application code
│   │   ├── agents/       # LangGraph agents
│   │   ├── database/     # Database connections (MongoDB, FAISS)
│   │   ├── models/       # Pydantic models
│   │   ├── routes/       # API routes
│   │   ├── services/     # Business logic
│   │   └── main.py       # FastAPI application
│   └── requirements.txt  # Backend dependencies
├── data/                 # Data storage
│   ├── processed/        # Processed data
│   └── raw/              # Raw data
├── frontend/             # React frontend
│   ├── public/           # Static files
│   ├── src/              # Source code
│   │   ├── components/   # React components
│   │   ├── pages/        # Page components
│   │   └── services/     # API services
│   └── package.json      # Frontend dependencies
├── notebooks/            # Jupyter notebooks
├── scripts/              # Utility scripts
└── README.md             # Project documentation
```
