# JobWiseAI Documentation

## Overview
JobWiseAI is an intelligent job market assistant that leverages modern AI and software technologies to help users improve their CVs, identify missing qualifications for specific jobs, and recommend relevant job opportunities.

---

## Project Structure

- **Software Parts**
  - Backend (FastAPI, MongoDB, FAISS)
  - Frontend (React.js)
  - Data Storage (MongoDB, FAISS, file system)
  - Scripts (Python utilities)
  - Notebooks (Jupyter for prototyping)

- **AI Parts**
  - RAG (Retrieval-Augmented Generation)
  - LangChain, LangGraph, LangSmith (LLM orchestration, agent workflows)
  - Resume Parsing (spaCy or similar NLP)
  - Semantic Search (FAISS)

---

## Technologies Used

- **Python**: Main backend and AI logic
- **FastAPI**: REST API framework
- **LangChain, LangGraph, LangSmith**: LLM orchestration, agent workflows, and experiment tracking
- **FAISS**: Vector similarity search for semantic matching
- **MongoDB**: NoSQL database for storing user and job data
- **React.js**: Frontend user interface with cyber-inspired theming
- **Material-UI**: Component library with custom cyber theme overrides
- **spaCy**: NLP for resume parsing
- **Scrapy/BeautifulSoup**: Web scraping for job data
- **Docker**: Containerization (recommended for deployment)

## Frontend Interface Design

### Cyber-Inspired Theme Architecture

**Visual Design System:**
- **Primary Colors**: Dominant black backgrounds (#000000, #121212) for professional cyber aesthetic
- **Accent Colors**: Bright neon blue highlights (#00BFFF, #1E90FF, #00FFFF) for interactive elements
- **Gradient System**: Subtle dark gray gradients for visual depth and modern appeal
- **Typography**: Material-UI typography with cyber-themed color overrides

**Component Theming:**
```javascript
// Custom Material-UI theme overrides for cyber aesthetic
const cyberTheme = createTheme({
  palette: {
    mode: 'dark',
    primary: { main: '#00BFFF' },     // Bright cyber blue
    secondary: { main: '#00FFFF' },   // Cyan accents
    background: {
      default: '#000000',             // Pure black
      paper: '#121212'                // Dark gray
    }
  },
  components: {
    // Extensive component overrides for consistent cyber styling
    MuiToolbar: { styleOverrides: { root: { height: '100px' } } },
    MuiDrawer: { styleOverrides: { paper: { background: 'linear-gradient()' } } }
  }
});
```

### Interface Layout Structure

**Sidebar Navigation (100px height):**
- JobWiseAI logo integration (90px optimized size)
- Seamless transition from logo to text-based branding
- Cyber-themed gradient background with neon blue accents
- Professional styling with hover effects and smooth transitions

**Main Header (100px height):**
- Dynamic chat context indicators with ChatIcon integration
- Seamless height alignment with sidebar for visual cohesion
- Contextual header content based on user interaction state
- Consistent cyber theming with gradient backgrounds

**ChatCV Interface Component:**
- Real-time conversational CV processing interface
- Material-UI components with cyber theme overrides
- Responsive design maintaining cyber aesthetic across screen sizes
- Professional user experience with accessibility considerations

---

## User Interface & Experience

### ChatCVInterface Component (`frontend/src/components/ChatCVInterface.js`)

**Purpose**: Main interface component providing seamless CV processing through conversational interface with professional cyber-inspired design.

**Key Features**:
- **Cyber Theme Integration**: Complete Material-UI theme overrides for consistent black/neon blue aesthetic
- **Seamless Navigation**: Integrated sidebar and main header with perfect 100px height alignment
- **Dynamic Content**: Contextual header updates based on chat state and user interactions
- **Professional UX**: Balance of visual impact and usability for enterprise-grade applications

**Technical Implementation**:
```javascript
// Cyber theme with comprehensive Material-UI overrides
const cyberTheme = createTheme({
  palette: {
    mode: 'dark',
    primary: { main: '#00BFFF' },
    background: { default: '#000000', paper: '#121212' }
  },
  components: {
    // 50+ component overrides for consistent cyber styling
    MuiToolbar: { styleOverrides: { root: { minHeight: '100px !important' } } },
    MuiDrawer: { styleOverrides: { paper: { background: 'gradient effects' } } }
  }
});
```

**Layout Architecture**:
- **Sidebar**: Logo → "JobWiseAI" branding with 100px toolbar height
- **Main Area**: ChatIcon → Dynamic chat content with matching 100px header
- **Visual Cohesion**: Seamless integration between navigation components

### User Experience Improvements

**Before**: Standard Material-UI light theme with default component styling
**After**: Professional cyber-inspired interface with:
- Dominant black backgrounds for reduced eye strain
- Bright neon blue accents for clear visual hierarchy
- Seamless component integration for professional appearance
- Consistent 100px height toolbars for perfect alignment

**Impact on User Interaction**:
- Enhanced visual appeal while maintaining professional standards
- Clear navigation hierarchy through consistent cyber theming
- Improved focus on content through strategic use of neon accents
- Modern aesthetic that appeals to technical and non-technical users

---

## Feature Breakdown & Steps

### 1. CV Processing & Analysis (Updated to In-Memory Approach)
- **Software**: React.js (upload UI), FastAPI (API endpoint), FAISS (vector storage), MongoDB (session metadata)
- **AI**: spaCy (NLP parsing), sentence-transformers (embeddings), FAISS (similarity search)
- **Privacy Focus**: Files processed in-memory, no permanent file storage
- **Steps**:
  1. User uploads CV via frontend (temporary processing only)
  2. Backend processes CV in-memory without saving files
  3. CV text extraction and skill identification using spaCy
  4. Generate embeddings using sentence-transformers
  5. Store embeddings in FAISS for similarity matching
  6. Store minimal session metadata in MongoDB

#### CV Processing Implementation Details (New In-Memory Approach)

##### Backend Services Architecture

**1. CV Processing Service** (`backend/app/services/cv_processing_service.py`):
- **In-Memory Text Extraction**: Processes PDF/DOCX files without saving to disk
- **Skill Extraction**: Uses spaCy and custom skill patterns for identification
- **Embedding Generation**: Creates vector embeddings using sentence-transformers
- **Privacy Focused**: No permanent file storage, only temporary processing

```python
class CVProcessingService:
    def extract_text_from_bytes(self, file_content: bytes, filename: str) -> str:
        # Extract text directly from bytes without saving file
    
    def extract_skills(self, text: str) -> List[str]:
        # NLP-based skill extraction using spaCy
    
    def generate_embeddings(self, text: str) -> np.ndarray:
        # Generate vector embeddings using sentence-transformers
    
    def process_cv(self, file_content: bytes, filename: str, metadata: Dict) -> Dict:
        # Complete in-memory processing workflow
```

**2. CV Embeddings Service** (`backend/app/services/cv_embeddings_service.py`):
- **FAISS Integration**: Manages vector storage and similarity search
- **Dynamic Index Management**: Handles FAISS index creation and updates
- **Similarity Search**: Finds similar CVs based on vector embeddings

```python
class CVEmbeddingsService:
    def add_cv_embedding(self, cv_id: str, embedding: np.ndarray, metadata: Dict):
        # Add CV embedding to FAISS index
    
    def search_similar_cvs(self, cv_id: str, k: int = 5) -> List[Dict]:
        # Find similar CVs using vector similarity
    
    def search_by_text(self, query_text: str, k: int = 10) -> List[Dict]:
        # Search CVs by text query using embeddings
```

##### API Endpoints (New Routes)

**CV Processing API** (`backend/app/routes/cv_processing.py`):
- `POST /api/cv-process/process` - Upload and process CV in-memory
- `GET /api/cv-process/similar/{cv_id}` - Find similar CVs for career insights and benchmarking
- `POST /api/cv-process/search` - Search CVs by keywords/skills to find role models
- `GET /api/cv-process/stats` - Get processing statistics and analytics

**Purpose of CV Similarity Search**:
The CV similarity feature enables powerful career intelligence by finding professionals with similar backgrounds. This helps users:
1. **Career Path Discovery**: Find role models and see career progression examples
2. **Skill Gap Analysis**: Identify missing skills by comparing to more advanced similar profiles
3. **Market Intelligence**: Understand salary ranges and job opportunities for similar backgrounds
4. **Learning Roadmap**: Get insights into what skills to develop next based on peer success
5. **Networking**: Discover potential mentors or connections with similar experience

##### Frontend Component (Updated)

**CV Processor Component** (`frontend/src/components/CVProcessor.js`):
- **Drag & Drop Upload**: Modern file upload interface
- **Real-time Processing**: Shows processing steps and progress
- **Results Display**: Shows extracted skills, experience, and similarity matches
- **Privacy Notice**: Informs users about temporary processing approach

##### Database Changes

**MongoDB Integration** (`backend/app/database/mongodb.py`):
- **Session Storage**: Only stores minimal session metadata
- **No File Storage**: Removed all Google Drive and file storage references
- **Privacy Compliance**: Minimal data retention approach

```python
async def store_cv_session(session_data: Dict) -> str:
    """Store minimal CV processing session metadata"""
    # Only stores processing metadata, not file content
```

##### Dependencies and Setup

**Updated Requirements**:
```
sentence-transformers  # For generating CV embeddings
faiss-cpu             # Vector similarity search
spacy                 # NLP processing
pdfminer.six          # PDF text extraction
docx2txt              # DOCX text extraction
```

**Required Setup Commands**:
```bash
pip install spacy faiss-cpu sentence-transformers
python -m spacy download en_core_web_sm
```

#### Migration from Google Drive Approach

**Removed Components**:
- Google Drive API integration and service account setup
- File storage and retrieval systems
- Google Drive authentication and credentials management
- Permanent file storage in cloud storage

**Benefits of New Approach**:
1. **Privacy First**: No permanent file storage reduces privacy concerns
2. **No Storage Quotas**: Eliminates Google Drive storage limitations
3. **Faster Processing**: Direct in-memory processing without file I/O
4. **Simplified Setup**: No need for Google Cloud Platform setup
5. **Cost Effective**: No cloud storage costs for CV files
6. **GDPR Compliant**: Minimal data retention by design

**Technical Improvements**:
1. **Vector Similarity**: FAISS enables intelligent CV matching
2. **Modern NLP**: Uses state-of-the-art sentence transformers
3. **Scalable Architecture**: FAISS scales better than file-based systems
4. **Real-time Processing**: Immediate feedback without file upload delays

### 2. Job Matching & Recommendations
- **Software**: FastAPI (API), MongoDB (job data), React.js (display)
- **AI**: FAISS (semantic search), LangChain (matching logic)
- **Steps**:
  1. User requests job recommendations
  2. Backend retrieves user profile and available jobs
  3. FAISS finds semantically similar jobs
  4. Results shown in frontend

### 3. Qualification Gap Analysis
- **Software**: FastAPI (API), React.js (display)
- **AI**: LangChain (compare CV to job requirements)
- **Steps**:
  1. User selects a job/company/position
  2. Backend compares CV data to job requirements
  3. Missing qualifications are identified and returned

### 4. Job Scraping & External Recommendations
- **Software**: Scrapy/BeautifulSoup (scraping), FastAPI (API), MongoDB (store jobs)
- **AI**: (optional) LLMs to summarize or filter scraped jobs
- **Steps**:
  1. Scraper collects jobs from external sites
  2. Jobs are stored in database
  3. Backend recommends reachable jobs and suggests other job sites

---

## Design Decisions & Best Practices

### Frontend Architecture Choices

**Material-UI Integration**:
- **Rationale**: Provides comprehensive component library with excellent theming capabilities
- **Cyber Theme Implementation**: Custom theme overrides maintain design consistency across 50+ components
- **Accessibility**: Material-UI's built-in accessibility features preserved through thoughtful color choices

**Color Palette Strategy**:
- **Dominant Black (#000000, #121212)**: Professional appearance with reduced eye strain for extended use
- **Neon Blue Accents (#00BFFF, #1E90FF, #00FFFF)**: Clear visual hierarchy and modern tech aesthetic
- **Gradient Backgrounds**: Subtle visual depth without compromising readability

**Layout Design Principles**:
- **Consistent Heights**: 100px toolbars ensure perfect alignment between sidebar and main header
- **Seamless Integration**: Visual cohesion between navigation components enhances user experience
- **Responsive Considerations**: Cyber theme maintains consistency across different screen sizes

### Future Frontend Enhancements

**Potential Improvements**:
1. **Animation System**: Add subtle cyber-themed animations for enhanced user engagement
2. **Theme Customization**: Allow users to adjust neon accent colors while maintaining cyber aesthetic
3. **Advanced Layouts**: Implement additional page layouts using established cyber design system
4. **Performance Optimization**: Implement code splitting for component library efficiency

**Scalability Considerations**:
- **Component Library**: Cyber theme system can be extended to new components
- **Design System**: Established color palette and styling patterns for consistent expansion
- **Maintainability**: Centralized theme configuration enables easy global style updates

---

## Learning Resources

### Backend & AI
- **FastAPI**: https://fastapi.tiangolo.com/
- **LangChain**: https://python.langchain.com/docs/
- **LangGraph**: https://langchain-ai.github.io/langgraph/
- **LangSmith**: https://docs.smith.langchain.com/
- **FAISS**: https://github.com/facebookresearch/faiss
- **MongoDB**: https://www.mongodb.com/docs/
- **spaCy**: https://spacy.io/usage
- **Scrapy**: https://docs.scrapy.org/en/latest/

### Frontend & UI
- **React.js**: https://react.dev/learn
- **Material-UI**: https://mui.com/material-ui/getting-started/
- **Material-UI Theming**: https://mui.com/material-ui/customization/theming/
- **Material-UI Components**: https://mui.com/material-ui/react-app-bar/
- **React Component Patterns**: https://react.dev/learn/thinking-in-react

### Design & UX
- **Cyber Design Principles**: Modern dark theme aesthetics with neon accents
- **Accessibility Guidelines**: https://www.w3.org/WAI/WCAG21/quickref/
- **Color Theory**: Professional color palette selection for technical interfaces

---

## Next Steps
- Explore each technology’s documentation above
- Review the code in each folder to see how these parts are implemented
- Use the notebooks for experimentation and learning

---

This documentation gives you a roadmap for both the software and AI components of JobWiseAI. Expand each section as you learn and build!