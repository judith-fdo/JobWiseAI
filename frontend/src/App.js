// Main App component - Luxury Chat-based CV Interface
import React from 'react';
import ChatCVInterface from './components/ChatCVInterface';
import { ThemeProvider, createTheme } from '@mui/material/styles';
import CssBaseline from '@mui/material/CssBaseline';
import './App.css';

// Dark Mode Luxury theme with glowing gold
const theme = createTheme({
  palette: {
    mode: 'dark',
    primary: {
      main: '#D4AF37', // Metallic gold
      light: '#F4D03F',
      dark: '#B7950B',
      contrastText: '#000000',
    },
    secondary: {
      main: '#1a1a1a', // Dark gray
      light: '#2a2a2a',
      dark: '#0a0a0a',
      contrastText: '#D4AF37',
    },
    background: {
      default: '#0a0a0a', // Very dark background
      paper: '#1a1a1a', // Dark paper
    },
    text: {
      primary: '#D4AF37',
      secondary: '#B8860B',
    },
  },
  typography: {
    fontFamily: '"Segoe UI", "Roboto", "Oxygen", "Ubuntu", "Cantarell", "Fira Sans", "Droid Sans", "Helvetica Neue", sans-serif',
    h4: {
      fontWeight: 300,
      letterSpacing: '1px',
      color: '#D4AF37',
    },
    h6: {
      fontWeight: 400,
      letterSpacing: '0.5px',
      color: '#D4AF37',
    },
  },
  components: {
    MuiCssBaseline: {
      styleOverrides: {
        body: {
          background: 'linear-gradient(135deg, #0a0a0a 0%, #1a1a1a 25%, #000000 50%, #1a1a1a 75%, #0a0a0a 100%)',
          minHeight: '100vh',
          color: '#D4AF37',
        },
      },
    },
  },
});

function App() {
  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <ChatCVInterface />
    </ThemeProvider>
  );
}

export default App;
