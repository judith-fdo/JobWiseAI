import React, { useState } from 'react';
import axios from 'axios';
import { 
  Box, 
  Button, 
  CircularProgress, 
  Paper, 
  Typography, 
  Alert, 
  AlertTitle,
  List,
  ListItem,
  ListItemText,
  Divider,
  Chip,
  Card,
  CardContent,
  Grid
} from '@mui/material';
import { styled } from '@mui/material/styles';
import CloudUploadIcon from '@mui/icons-material/CloudUpload';
import AnalyticsIcon from '@mui/icons-material/Analytics';
import SearchIcon from '@mui/icons-material/Search';

// Custom styled components
const UploadBox = styled(Box)(({ theme }) => ({
  padding: theme.spacing(3),
  display: 'flex',
  flexDirection: 'column',
  alignItems: 'center',
  justifyContent: 'center',
  border: `2px dashed ${theme.palette.primary.main}`,
  borderRadius: theme.shape.borderRadius,
  cursor: 'pointer',
  backgroundColor: theme.palette.background.default,
  '&:hover': {
    backgroundColor: theme.palette.action.hover,
  },
  transition: 'background-color 0.3s'
}));

const HiddenInput = styled('input')({
  display: 'none'
});

const CVProcessor = () => {
  // State management
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  // Handle file selection
  const handleFileSelect = (event) => {
    const selectedFile = event.target.files[0];
    
    if (selectedFile) {
      // Validate file type
      if (
        selectedFile.type === 'application/pdf' || 
        selectedFile.type === 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
      ) {
        setFile(selectedFile);
        setError(null);
        setResult(null);
      } else {
        setError('Please select a PDF or DOCX file');
        setFile(null);
      }
    }
  };

  // Handle drag events
  const handleDragOver = (event) => {
    event.preventDefault();
  };

  const handleDrop = (event) => {
    event.preventDefault();
    
    if (event.dataTransfer.files && event.dataTransfer.files[0]) {
      const droppedFile = event.dataTransfer.files[0];
      
      // Validate file type
      if (
        droppedFile.type === 'application/pdf' || 
        droppedFile.type === 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
      ) {
        setFile(droppedFile);
        setError(null);
        setResult(null);
      } else {
        setError('Please select a PDF or DOCX file');
        setFile(null);
      }
    }
  };

  // Handle CV processing
  const handleProcess = async () => {
    if (!file) {
      setError('Please select a file first');
      return;
    }

    setLoading(true);
    setError(null);
    setResult(null);
    
    const formData = new FormData();
    formData.append('file', file);
    formData.append('user_id', 'demo_user'); // You can make this dynamic
    
    try {
      const response = await axios.post('http://localhost:8000/api/cv-process/process', formData, {
        headers: {
          'Content-Type': 'multipart/form-data'
        }
      });
      
      setResult(response.data);
      
    } catch (err) {
      console.error('Error processing CV:', err);
      setError(err.response?.data?.detail || 'Error processing CV. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <Paper elevation={3} sx={{ p: 4, maxWidth: 900, mx: 'auto', mt: 4 }}>
      <Typography variant="h4" gutterBottom align="center">
        AI-Powered CV Analysis
      </Typography>
      <Typography variant="body1" color="textSecondary" paragraph align="center">
        Upload your CV for instant analysis. We'll extract skills, generate embeddings, and find similar profiles.
      </Typography>

      {/* Error alert */}
      {error && (
        <Alert severity="error" sx={{ mb: 3 }}>
          <AlertTitle>Error</AlertTitle>
          {error}
        </Alert>
      )}

      {/* File upload area */}
      {!result && (
        <>
          <UploadBox 
            onDragOver={handleDragOver}
            onDrop={handleDrop}
            onClick={() => document.getElementById('cv-upload').click()}
            sx={{ mb: 3 }}
          >
            <HiddenInput
              id="cv-upload"
              type="file"
              accept=".pdf,.docx"
              onChange={handleFileSelect}
            />
            <CloudUploadIcon fontSize="large" color="primary" sx={{ mb: 2 }} />
            <Typography variant="h6">
              {file ? file.name : 'Drag & drop your CV here or click to browse'}
            </Typography>
            <Typography variant="body2" color="textSecondary">
              Supported formats: PDF, DOCX • No storage - processed instantly
            </Typography>
          </UploadBox>

          <Box display="flex" justifyContent="center">
            <Button
              variant="contained"
              color="primary"
              disabled={!file || loading}
              onClick={handleProcess}
              startIcon={loading ? <CircularProgress size={20} color="inherit" /> : <AnalyticsIcon />}
              sx={{ minWidth: 150 }}
            >
              {loading ? 'Processing...' : 'Analyze CV'}
            </Button>
          </Box>
        </>
      )}

      {/* Processing results */}
      {result && (
        <Box mt={2}>
          <Alert severity="success" sx={{ mb: 3 }}>
            <AlertTitle>Analysis Complete!</AlertTitle>
            Your CV has been processed successfully. No files were stored permanently.
          </Alert>

          <Grid container spacing={3}>
            {/* CV Summary */}
            <Grid item xs={12} md={6}>
              <Card>
                <CardContent>
                  <Typography variant="h6" gutterBottom>
                    CV Summary
                  </Typography>
                  <List dense>
                    <ListItem>
                      <ListItemText 
                        primary="File Processed" 
                        secondary={result.filename} 
                      />
                    </ListItem>
                    <Divider component="li" />
                    <ListItem>
                      <ListItemText 
                        primary="Text Length" 
                        secondary={`${result.text_length} characters`} 
                      />
                    </ListItem>
                    <Divider component="li" />
                    <ListItem>
                      <ListItemText 
                        primary="Skills Identified" 
                        secondary={`${Object.values(result.skills || {}).flat().length} skills found across ${Object.keys(result.skills || {}).length} categories`} 
                      />
                    </ListItem>
                    <Divider component="li" />
                    <ListItem>
                      <ListItemText 
                        primary="AI Embeddings" 
                        secondary={result.has_embeddings ? 'Generated successfully' : 'Generation failed'} 
                      />
                    </ListItem>
                  </List>
                </CardContent>
              </Card>
            </Grid>

            {/* Skills */}
            <Grid item xs={12}>
              <Card>
                <CardContent>
                  <Typography variant="h6" gutterBottom>
                    Extracted Skills
                  </Typography>
                  {result.skills && Object.keys(result.skills).length > 0 ? (
                    <Box>
                      {/* Technical Skills */}
                      {result.skills.technical && result.skills.technical.length > 0 && (
                        <Box sx={{ mb: 2 }}>
                          <Typography variant="subtitle1" color="primary" gutterBottom>
                            Technical Skills ({result.skills.technical.length})
                          </Typography>
                          <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1 }}>
                            {result.skills.technical.map((skill, index) => (
                              <Chip 
                                key={index}
                                label={skill}
                                color="primary"
                                variant="outlined"
                              />
                            ))}
                          </Box>
                        </Box>
                      )}
                      
                      {/* Soft Skills */}
                      {result.skills.soft && result.skills.soft.length > 0 && (
                        <Box sx={{ mb: 2 }}>
                          <Typography variant="subtitle1" color="secondary" gutterBottom>
                            Soft Skills ({result.skills.soft.length})
                          </Typography>
                          <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1 }}>
                            {result.skills.soft.map((skill, index) => (
                              <Chip 
                                key={index}
                                label={skill}
                                color="secondary"
                                variant="outlined"
                              />
                            ))}
                          </Box>
                        </Box>
                      )}
                      
                      {/* Languages */}
                      {result.skills.languages && result.skills.languages.length > 0 && (
                        <Box sx={{ mb: 2 }}>
                          <Typography variant="subtitle1" color="success" gutterBottom>
                            Languages ({result.skills.languages.length})
                          </Typography>
                          <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1 }}>
                            {result.skills.languages.map((language, index) => (
                              <Chip 
                                key={index}
                                label={language}
                                color="success"
                                variant="outlined"
                              />
                            ))}
                          </Box>
                        </Box>
                      )}
                      
                      {/* Certifications */}
                      {result.skills.certifications && result.skills.certifications.length > 0 && (
                        <Box sx={{ mb: 2 }}>
                          <Typography variant="subtitle1" color="warning" gutterBottom>
                            Certifications ({result.skills.certifications.length})
                          </Typography>
                          <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1 }}>
                            {result.skills.certifications.map((cert, index) => (
                              <Chip 
                                key={index}
                                label={cert}
                                color="warning"
                                variant="outlined"
                              />
                            ))}
                          </Box>
                        </Box>
                      )}
                    </Box>
                  ) : (
                    <Typography variant="body2" color="textSecondary">
                      No skills identified
                    </Typography>
                  )}
                </CardContent>
              </Card>
            </Grid>

            {/* Similar CVs */}
            {result.similar_cvs && result.similar_cvs.length > 0 && (
              <Grid item xs={12}>
                <Card>
                  <CardContent>
                    <Typography variant="h6" gutterBottom sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                      <SearchIcon />
                      Similar Profiles Found
                    </Typography>
                    <List>
                      {result.similar_cvs.map((similarCV, index) => (
                        <React.Fragment key={similarCV.cv_id}>
                          <ListItem>
                            <ListItemText
                              primary={similarCV.filename}
                              secondary={
                                <Box>
                                  <Typography variant="body2">
                                    Similarity: {(similarCV.similarity_score * 100).toFixed(1)}%
                                  </Typography>
                                  <Box sx={{ mt: 1, display: 'flex', flexWrap: 'wrap', gap: 0.5 }}>
                                    {(() => {
                                      // Handle both old array format and new dictionary format
                                      const skills = Array.isArray(similarCV.skills) 
                                        ? similarCV.skills 
                                        : Object.values(similarCV.skills || {}).flat();
                                      
                                      return (
                                        <>
                                          {skills.slice(0, 5).map((skill, skillIndex) => (
                                            <Chip 
                                              key={skillIndex}
                                              label={skill}
                                              size="small"
                                              variant="outlined"
                                            />
                                          ))}
                                          {skills.length > 5 && (
                                            <Chip 
                                              label={`+${skills.length - 5} more`}
                                              size="small"
                                              variant="outlined"
                                              color="secondary"
                                            />
                                          )}
                                        </>
                                      );
                                    })()}
                                  </Box>
                                </Box>
                              }
                            />
                          </ListItem>
                          {index < result.similar_cvs.length - 1 && <Divider component="li" />}
                        </React.Fragment>
                      ))}
                    </List>
                  </CardContent>
                </Card>
              </Grid>
            )}

            {/* FAISS Storage Status */}
            <Grid item xs={12}>
              <Card>
                <CardContent>
                  <Typography variant="h6" gutterBottom>
                    Processing Status
                  </Typography>
                  <Box sx={{ display: 'flex', gap: 2 }}>
                    <Chip 
                      label={result.stored_in_faiss ? "Stored in FAISS Database" : "FAISS Storage Failed"}
                      color={result.stored_in_faiss ? "success" : "error"}
                    />
                    <Chip 
                      label="No Permanent File Storage"
                      color="info"
                    />
                    <Chip 
                      label="Privacy Protected"
                      color="success"
                    />
                  </Box>
                </CardContent>
              </Card>
            </Grid>
          </Grid>

          {/* Process another CV button */}
          <Box display="flex" justifyContent="center" mt={3}>
            <Button
              variant="outlined"
              onClick={() => {
                setFile(null);
                setResult(null);
                setError(null);
              }}
            >
              Process Another CV
            </Button>
          </Box>
        </Box>
      )}
    </Paper>
  );
};

export default CVProcessor;