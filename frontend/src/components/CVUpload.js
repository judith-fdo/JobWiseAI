import React, { useState } from 'react';
import axios from 'axios';

const CVUpload = ({ onUploadSuccess }) => {
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [uploadSuccess, setUploadSuccess] = useState(false);

  const handleFileChange = (e) => {
    const selectedFile = e.target.files[0];
    setFile(selectedFile);
    setError(null);
  };

  const validateFile = (file) => {
    if (!file) {
      setError('Please select a file');
      return false;
    }

    const allowedTypes = ['application/pdf', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'];
    if (!allowedTypes.includes(file.type)) {
      setError('Only PDF and DOCX files are allowed');
      return false;
    }

    const maxSize = 5 * 1024 * 1024; // 5 MB
    if (file.size > maxSize) {
      setError('File size must be less than 5 MB');
      return false;
    }

    return true;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!validateFile(file)) return;
    
    const formData = new FormData();
    formData.append('file', file);
    
    setLoading(true);
    setError(null);
    
    try {
      const response = await axios.post('http://localhost:8000/api/cv/upload', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });
      
      setUploadSuccess(true);
      setLoading(false);
      
      if (onUploadSuccess && response.data) {
        onUploadSuccess(response.data);
      }
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to upload CV');
      setLoading(false);
    }
  };

  return (
    <div className="cv-upload-container">
      <h2>Upload Your CV</h2>
      <p>Supported formats: PDF, DOCX (Max 5MB)</p>
      
      {uploadSuccess ? (
        <div className="success-message">
          <p>CV uploaded successfully!</p>
          <button 
            onClick={() => {
              setFile(null);
              setUploadSuccess(false);
            }}
          >
            Upload Another CV
          </button>
        </div>
      ) : (
        <form onSubmit={handleSubmit}>
          <div className="file-input-container">
            <input 
              type="file" 
              onChange={handleFileChange} 
              accept=".pdf,.docx" 
              id="cv-upload" 
            />
            <label htmlFor="cv-upload" className="file-label">
              {file ? file.name : 'Choose File'}
            </label>
          </div>
          
          {error && <p className="error-message">{error}</p>}
          
          <button 
            type="submit" 
            disabled={!file || loading}
            className="upload-button"
          >
            {loading ? 'Uploading...' : 'Upload CV'}
          </button>
        </form>
      )}
    </div>
  );
};

export default CVUpload;