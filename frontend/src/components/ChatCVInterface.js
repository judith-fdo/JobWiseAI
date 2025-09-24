// Chat-based CV processing interface with sidebar navigation
import React, { useState, useEffect, useCallback } from 'react';
import { createTheme, ThemeProvider } from '@mui/material/styles';
import {
    Box,
    Drawer,
    AppBar,
    Toolbar,
    Typography,
    IconButton,
    List,
    ListItem,
    ListItemText,
    ListItemButton,
    Divider,
    Button,
    TextField,
    Dialog,
    DialogTitle,
    DialogContent,
    DialogActions,
    Chip,
    Paper,
    Grid,
    Card,
    CardContent,
    Fab,
    Menu,
    MenuItem,
    Alert,
    Snackbar,
    CircularProgress,
    Backdrop
} from '@mui/material';
import {
    Menu as MenuIcon,
    Add as AddIcon,
    CloudUpload as UploadIcon,
    MoreVert as MoreVertIcon,
    Delete as DeleteIcon,
    Edit as EditIcon,
    Chat as ChatIcon,
    Description as CVIcon
} from '@mui/icons-material';

const drawerWidth = 280;

// Cyber-Inspired Dark Mode with Neon Blue Palette
const customTheme = createTheme({
    palette: {
        mode: 'dark',
        primary: {
            main: '#00BFFF', // Bright neon blue
            light: '#00FFFF',
            dark: '#1E90FF',
            contrastText: '#000000',
        },
        secondary: {
            main: '#2A2A2A', // Dark gray
            light: '#1C1C1C',
            dark: '#121212',
            contrastText: '#FFFFFF',
        },
        background: {
            default: '#000000', // Pure black background
            paper: '#121212', // Card background
        },
        text: {
            primary: '#FFFFFF', // Pure white text
            secondary: '#B0B0B0', // Light gray text
        },
    },
    typography: {
        h6: {
            fontWeight: 600,
            letterSpacing: '0.025em',
            color: '#FFFFFF',
        },
        h5: {
            fontWeight: 500,
            letterSpacing: '0.025em',
            color: '#FFFFFF',
        },
        body1: {
            lineHeight: 1.6,
            color: '#FFFFFF',
        },
        body2: {
            color: '#B0B0B0',
        },
    },
    components: {
        MuiAppBar: {
            styleOverrides: {
                root: {
                    background: 'linear-gradient(135deg, #000000 0%, #121212 100%)',
                    color: '#ffffff',
                    boxShadow: '0 4px 20px rgba(0, 191, 255, 0.4), 0 0 40px rgba(0, 255, 255, 0.3)',
                    borderBottom: 'none',
                },
            },
        },
        MuiDrawer: {
            styleOverrides: {
                paper: {
                    background: 'linear-gradient(135deg, #000000 0%, #121212 100%)',
                    borderRight: 'none',
                    boxShadow: '2px 0 20px rgba(0, 0, 0, 0.7), 2px 0 10px rgba(0, 191, 255, 0.1)',
                },
            },
        },
        MuiListItemButton: {
            styleOverrides: {
                root: {
                    borderRadius: '6px',
                    margin: '2px 8px',
                    transition: 'all 0.3s ease',
                    color: '#FFFFFF',
                    '&:hover': {
                        backgroundColor: '#1C1C1C',
                        transform: 'translateX(4px)',
                        boxShadow: '0 0 10px rgba(0, 191, 255, 0.3)',
                    },
                    '&.Mui-selected': {
                        background: 'linear-gradient(135deg, rgba(0, 191, 255, 0.2) 0%, rgba(0, 255, 255, 0.1) 100%)',
                        borderLeft: '3px solid #00BFFF',
                        color: '#00FFFF',
                        fontWeight: 500,
                        boxShadow: '0 0 15px rgba(0, 191, 255, 0.4)',
                        '&:hover': {
                            background: 'linear-gradient(135deg, rgba(0, 191, 255, 0.3) 0%, rgba(0, 255, 255, 0.15) 100%)',
                            boxShadow: '0 0 20px rgba(0, 191, 255, 0.5)',
                        },
                    },
                },
            },
        },
        MuiButton: {
            styleOverrides: {
                contained: {
                    borderRadius: '6px',
                    textTransform: 'none',
                    fontWeight: 600,
                    padding: '10px 20px',
                    letterSpacing: '0.05em',
                    background: 'linear-gradient(135deg, #00BFFF 0%, #00FFFF 100%)',
                    color: '#000000',
                    boxShadow: '0 2px 8px rgba(0, 191, 255, 0.4), 0 0 15px rgba(0, 255, 255, 0.2)',
                    transition: 'all 0.3s ease',
                    '&:hover': {
                        background: 'linear-gradient(135deg, #1E90FF 0%, #00BFFF 100%)',
                        transform: 'translateY(-1px)',
                        boxShadow: '0 4px 12px rgba(0, 191, 255, 0.5), 0 0 25px rgba(0, 255, 255, 0.3)',
                    },
                },
                outlined: {
                    borderRadius: '6px',
                    textTransform: 'none',
                    fontWeight: 500,
                    padding: '10px 20px',
                    letterSpacing: '0.025em',
                    borderWidth: '1px',
                    borderColor: '#00BFFF',
                    color: '#00BFFF',
                    transition: 'all 0.3s ease',
                    '&:hover': {
                        borderColor: '#00FFFF',
                        background: 'rgba(0, 191, 255, 0.1)',
                        color: '#00FFFF',
                        transform: 'translateY(-1px)',
                        boxShadow: '0 0 15px rgba(0, 191, 255, 0.3)',
                    },
                },
            },
        },
        MuiCard: {
            styleOverrides: {
                root: {
                    borderRadius: '8px',
                    background: 'linear-gradient(145deg, #121212 0%, #1C1C1C 100%)',
                    boxShadow: '0 4px 12px rgba(0, 0, 0, 0.6)',
                    border: '1px solid #2A2A2A',
                    transition: 'all 0.3s ease',
                    '&:hover': {
                        transform: 'translateY(-2px)',
                        boxShadow: '0 8px 24px rgba(0, 0, 0, 0.7), 0 0 15px rgba(0, 191, 255, 0.2)',
                        border: '1px solid rgba(0, 191, 255, 0.4)',
                    },
                },
            },
        },
        MuiPaper: {
            styleOverrides: {
                root: {
                    borderRadius: '8px',
                    background: 'linear-gradient(145deg, #121212 0%, #1C1C1C 100%)',
                    boxShadow: '0 4px 12px rgba(0, 0, 0, 0.6)',
                    border: '1px solid #2A2A2A',
                },
            },
        },
        MuiFab: {
            styleOverrides: {
                root: {
                    background: 'linear-gradient(135deg, #00BFFF 0%, #00FFFF 100%)',
                    color: '#000000',
                    boxShadow: '0 4px 16px rgba(0, 191, 255, 0.4), 0 0 20px rgba(0, 255, 255, 0.2)',
                    '&:hover': {
                        background: 'linear-gradient(135deg, #1E90FF 0%, #00BFFF 100%)',
                        transform: 'scale(1.05)',
                        boxShadow: '0 6px 20px rgba(0, 191, 255, 0.5), 0 0 30px rgba(0, 255, 255, 0.3)',
                    },
                },
            },
        },
        MuiTextField: {
            styleOverrides: {
                root: {
                    '& .MuiOutlinedInput-root': {
                        borderRadius: '6px',
                        background: '#1C1C1C',
                        color: '#FFFFFF',
                        '& fieldset': {
                            borderColor: '#2A2A2A',
                            borderWidth: '1px',
                        },
                        '&:hover fieldset': {
                            borderColor: '#00BFFF',
                            boxShadow: '0 0 8px rgba(0, 191, 255, 0.2)',
                        },
                        '&.Mui-focused fieldset': {
                            borderColor: '#00FFFF',
                            borderWidth: '2px',
                            boxShadow: '0 0 15px rgba(0, 255, 255, 0.3)',
                        },
                    },
                    '& .MuiInputLabel-root': {
                        color: '#B0B0B0',
                        '&.Mui-focused': {
                            color: '#00FFFF',
                        },
                    },
                },
            },
        },
        MuiDialog: {
            styleOverrides: {
                paper: {
                    borderRadius: '8px',
                    background: 'linear-gradient(145deg, #121212 0%, #1C1C1C 100%)',
                    border: '1px solid rgba(0, 191, 255, 0.4)',
                    boxShadow: '0 20px 60px rgba(0, 0, 0, 0.8), 0 0 40px rgba(0, 191, 255, 0.3)',
                },
            },
        },
        MuiToolbar: {
            styleOverrides: {
                root: {
                    '&.MuiToolbar-root': {
                        minHeight: '64px',
                        background: 'transparent',
                    },
                },
            },
        },
        MuiDivider: {
            styleOverrides: {
                root: {
                    borderColor: '#2A2A2A',
                    '&::after': {
                        content: '""',
                        position: 'absolute',
                        top: 0,
                        left: 0,
                        right: 0,
                        height: '1px',
                        background: 'linear-gradient(90deg, transparent, rgba(0, 191, 255, 0.3), transparent)',
                        pointerEvents: 'none',
                    },
                },
            },
        },
    },
});

const ChatCVInterface = () => {
    // State management
    const [mobileOpen, setMobileOpen] = useState(false);
    const [chatSessions, setChatSessions] = useState([]);
    const [currentChatId, setCurrentChatId] = useState(null);
    const [currentChat, setCurrentChat] = useState(null);
    const [loading, setLoading] = useState(false);
    const [uploadLoading, setUploadLoading] = useState(false);
    const [dragActive, setDragActive] = useState(false);
  
    
    // Dialog states
    const [newChatDialog, setNewChatDialog] = useState(false);
    const [renameChatDialog, setRenameChatDialog] = useState(false);
    const [chatMenuAnchor, setChatMenuAnchor] = useState(null);
    const [selectedChatForMenu, setSelectedChatForMenu] = useState(null);
    
    // Form states
    const [newChatName, setNewChatName] = useState('');
    const [renameValue, setRenameValue] = useState('');
    
    // Notification states
    const [snackbar, setSnackbar] = useState({ open: false, message: '', severity: 'info' });

    // Load chat sessions on component mount
    useEffect(() => {
        loadChatSessions();
    }, []);

    // Load specific chat when currentChatId changes
    useEffect(() => {
        if (currentChatId) {
            loadCurrentChat();
        }
    }, [currentChatId]);

    const showSnackbar = (message, severity = 'info') => {
        setSnackbar({ open: true, message, severity });
    };

    // API calls
    const loadChatSessions = useCallback(async () => {
        try {
            setLoading(true);
            const response = await fetch('http://127.0.0.1:8000/api/chat/list');
            const data = await response.json();
            
            if (data.success) {
                setChatSessions(data.chat_sessions);
                
                // Auto-select first chat if none selected
                if (data.chat_sessions.length > 0 && !currentChatId) {
                    setCurrentChatId(data.chat_sessions[0].chat_id);
                }
            }
        } catch (error) {
            console.error('Failed to load chat sessions:', error);
            showSnackbar('Failed to load chat sessions', 'error');
        } finally {
            setLoading(false);
        }
    }, [currentChatId]);

    const loadCurrentChat = useCallback(async () => {
        if (!currentChatId) return;
        
        try {
            const response = await fetch(`http://127.0.0.1:8000/api/chat/${currentChatId}`);
            const data = await response.json();
            
            if (data.success) {
                setCurrentChat(data.chat_session);
            }
        } catch (error) {
            console.error('Failed to load chat:', error);
            showSnackbar('Failed to load chat data', 'error');
        }
    }, [currentChatId]);

    const createNewChat = async () => {
        if (!newChatName.trim()) return;
        
        try {
            const body = new URLSearchParams();
            body.append('chat_name', newChatName);
            
            const response = await fetch('http://127.0.0.1:8000/api/chat/create', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/x-www-form-urlencoded',
                },
                body: body
            });
            
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            
            const data = await response.json();
            
            if (data.success) {
                setNewChatDialog(false);
                setNewChatName('');
                await loadChatSessions();
                setCurrentChatId(data.chat_id);
                showSnackbar('Chat created successfully', 'success');
            } else {
                showSnackbar(data.message || 'Failed to create chat', 'error');
            }
        } catch (error) {
            console.error('Failed to create chat:', error);
            showSnackbar(`Failed to create chat: ${error.message}`, 'error');
        }
    };

    const renameChat = async () => {
        if (!renameValue.trim() || !selectedChatForMenu) return;
        
        try {
            const body = new URLSearchParams();
            body.append('new_name', renameValue);
            
            const response = await fetch(`http://127.0.0.1:8000/api/chat/${selectedChatForMenu}/rename`, {
                method: 'PUT',
                headers: {
                    'Content-Type': 'application/x-www-form-urlencoded',
                },
                body: body
            });
            
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            
            const data = await response.json();
            
            if (data.success) {
                setRenameChatDialog(false);
                setRenameValue('');
                setChatMenuAnchor(null);
                setSelectedChatForMenu(null);
                await loadChatSessions();
                showSnackbar('Chat renamed successfully', 'success');
            } else {
                showSnackbar(data.message || 'Failed to rename chat', 'error');
            }
        } catch (error) {
            console.error('Failed to rename chat:', error);
            showSnackbar(`Failed to rename chat: ${error.message}`, 'error');
        }
    };

    const deleteChat = async (chatId) => {
        try {
            const response = await fetch(`http://127.0.0.1:8000/api/chat/${chatId}`, {
                method: 'DELETE'
            });
            
            const data = await response.json();
            
            if (data.success) {
                await loadChatSessions();
                if (currentChatId === chatId) {
                    setCurrentChatId(null);
                    setCurrentChat(null);
                }
                showSnackbar('Chat deleted successfully', 'success');
            }
        } catch (error) {
            console.error('Failed to delete chat:', error);
            showSnackbar('Failed to delete chat', 'error');
        }
    };

    const uploadCV = async (file) => {
        if (!currentChatId) {
            showSnackbar('Please select a chat session first', 'warning');
            return;
        }
        
        try {
            setUploadLoading(true);
            const formData = new FormData();
            formData.append('file', file);
            
            const response = await fetch(`http://127.0.0.1:8000/api/chat/${currentChatId}/upload`, {
                method: 'POST',
                body: formData
            });
            
            const data = await response.json();
            
            if (data.error) {
                showSnackbar(data.error, 'error');
            } else {
                showSnackbar('CV uploaded and processed successfully', 'success');
                await loadCurrentChat(); // Refresh current chat data
            }
        } catch (error) {
            console.error('Failed to upload CV:', error);
            showSnackbar('Failed to upload CV', 'error');
        } finally {
            setUploadLoading(false);
        }
    };

    // Event handlers
    const handleDrawerToggle = () => {
        setMobileOpen(!mobileOpen);
    };

    const handleFileUpload = (event) => {
        const file = event.target.files[0];
        if (file) {
            uploadCV(file);
        }
        event.target.value = ''; // Reset input
    };

    // Drag and drop handlers
    const handleDragEnter = (e) => {
        e.preventDefault();
        e.stopPropagation();
        setDragActive(true);
    };

    const handleDragLeave = (e) => {
        e.preventDefault();
        e.stopPropagation();
        setDragActive(false);
    };

    const handleDragOver = (e) => {
        e.preventDefault();
        e.stopPropagation();
    };

    const handleDrop = (e) => {
        e.preventDefault();
        e.stopPropagation();
        setDragActive(false);

        const files = Array.from(e.dataTransfer.files);
        const file = files[0];

        if (file) {
            // Validate file type
            const allowedTypes = ['application/pdf', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'];
            if (allowedTypes.includes(file.type)) {
                uploadCV(file);
            } else {
                showSnackbar('Please upload only PDF or DOCX files', 'error');
            }
        }
    };

    const handleChatMenuOpen = (event, chatId) => {
        event.stopPropagation();
        setChatMenuAnchor(event.currentTarget);
        setSelectedChatForMenu(chatId);
    };

    const handleChatMenuClose = () => {
        setChatMenuAnchor(null);
        setSelectedChatForMenu(null);
    };

    const openRenameDialog = () => {
        const chat = chatSessions.find(c => c.chat_id === selectedChatForMenu);
        
        const newName = window.prompt('Enter new chat name:', chat?.chat_name || '');
        if (newName && newName.trim() && newName !== chat?.chat_name) {
            handleRenameWithPrompt(newName.trim());
        }
        
        handleChatMenuClose();
    };

    const handleRenameWithPrompt = async (newName) => {
        if (!selectedChatForMenu) return;
        
        try {
            const body = new URLSearchParams();
            body.append('new_name', newName);
            
            const response = await fetch(`http://127.0.0.1:8000/api/chat/${selectedChatForMenu}/rename`, {
                method: 'PUT',
                headers: {
                    'Content-Type': 'application/x-www-form-urlencoded',
                },
                body: body
            });
            
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            
            const data = await response.json();
            
            if (data.success) {
                showSnackbar('Chat renamed successfully', 'success');
                await loadChatSessions();
            } else {
                throw new Error(data.message || 'Rename failed');
            }
        } catch (error) {
            console.error('Failed to rename chat:', error);
            showSnackbar('Failed to rename chat', 'error');
        }
    };

    const confirmDeleteChat = () => {
        if (selectedChatForMenu && window.confirm('Are you sure you want to delete this chat?')) {
            deleteChat(selectedChatForMenu);
        }
        handleChatMenuClose();
    };

    // Helper functions with muted cyber color palette for better readability
    const getSkillColor = (category) => {
        const colors = {
            'technical_skills': '#0F4C75',     // Dark blue (muted for readability)
            'soft_skills': '#1B4F72',         // Dark steel blue (muted)
            'languages': '#154360',           // Dark navy (muted)
            'certifications': '#1A5276'       // Dark cerulean (muted)
        };
        return colors[category] || '#2C3E50'; // Dark gray fallback
    };

    const renderSkills = (skills) => {
        if (!skills || typeof skills !== 'object') return null;
        
        return Object.entries(skills).map(([category, skillList]) => (
            <Box key={category} sx={{ mb: 2 }}>
                <Typography variant="subtitle2" sx={{ mb: 1, textTransform: 'capitalize' }}>
                    {category.replace('_', ' ')}:
                </Typography>
                <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 0.5 }}>
                    {skillList.map((skill, index) => (
                        <Chip
                            key={index}
                            label={skill}
                            size="small"
                            sx={{
                                backgroundColor: getSkillColor(category),
                                color: '#FFFFFF',
                                fontSize: '0.75rem',
                                fontWeight: 500,
                                border: '1px solid rgba(0, 191, 255, 0.2)',
                                boxShadow: '0 0 8px rgba(0, 191, 255, 0.1)',
                                '&:hover': {
                                    boxShadow: '0 0 12px rgba(0, 191, 255, 0.3)',
                                    transform: 'translateY(-1px)',
                                }
                            }}
                        />
                    ))}
                </Box>
            </Box>
        ));
    };

    // Sidebar content
    const drawerContent = (
        <Box>
            <Toolbar sx={{ 
                minHeight: '100px !important',
                height: '100px !important',
                background: 'linear-gradient(135deg, #000000 0%, #121212 100%)',
                borderBottom: 'none'
            }}>
                <img 
                    src="/logoWithName.png" 
                    alt="JobWiseAI Logo" 
                    style={{ 
                        height: '110px', 
                        marginRight: '3px',
                        marginLeft: '-20px',
                        marginTop: '-20px',
                        marginBottom: '-20px',
                        objectFit: 'contain'
                    }} 
                />
                
            </Toolbar>
            <Divider sx={{ 
                borderColor: '#2A2A2A', 
                boxShadow: '0 1px 10px rgba(0, 191, 255, 0.2)' 
            }} />
            
            <Box sx={{ p: 2 }}>
                <Button
                    variant="contained"
                    startIcon={<AddIcon />}
                    fullWidth
                    onClick={() => setNewChatDialog(true)}
                >
                    New Chat
                </Button>
            </Box>
            
            <Divider />
            
            <List>
                {chatSessions.map((chat) => (
                    <ListItem 
                        key={chat.chat_id} 
                        disablePadding
                        secondaryAction={
                            <IconButton
                                edge="end"
                                size="small"
                                onClick={(e) => {
                                    e.stopPropagation();
                                    handleChatMenuOpen(e, chat.chat_id);
                                }}
                            >
                                <MoreVertIcon />
                            </IconButton>
                        }
                    >
                        <ListItemButton
                            selected={currentChatId === chat.chat_id}
                            onClick={() => setCurrentChatId(chat.chat_id)}
                        >
                            <ListItemText
                                primary={chat.chat_name}
                                secondary={`${chat.cv_count} CVs`}
                            />
                        </ListItemButton>
                    </ListItem>
                ))}
            </List>
        </Box>
    );

    return (
        <ThemeProvider theme={customTheme}>
            <Box sx={{ display: 'flex' }}>


            {/* App Bar */}
            <AppBar
                position="fixed"
                sx={{
                    width: { sm: `calc(100% - ${drawerWidth}px)` },
                    ml: { sm: `${drawerWidth}px` },
                }}
            >
                <Toolbar sx={{ minHeight: '100px !important', height: '100px !important' }}>
                    <IconButton
                        color="inherit"
                        aria-label="open drawer"
                        edge="start"
                        onClick={handleDrawerToggle}
                        sx={{ mr: 2, display: { sm: 'none' } }}
                    >
                        <MenuIcon />
                    </IconButton>
                    <Box sx={{ display: 'flex', alignItems: 'center', flexGrow: 1 }}>
                        
                        <Typography variant="h5" noWrap component="div" sx={{ 
                            color: '#00FFFF',
                            textShadow: '0 0 10px rgba(0, 255, 255, 0.6), 0 0 20px rgba(0, 255, 255, 0.3)'
                        }}>
                            JobWiseAI
                        </Typography>
                    </Box>
                </Toolbar>
            </AppBar>

            {/* Drawer */}
            <Box
                component="nav"
                sx={{ width: { sm: drawerWidth }, flexShrink: { sm: 0 } }}
            >
                <Drawer
                    variant="temporary"
                    open={mobileOpen}
                    onClose={handleDrawerToggle}
                    ModalProps={{ keepMounted: true }}
                    sx={{
                        display: { xs: 'block', sm: 'none' },
                        '& .MuiDrawer-paper': { boxSizing: 'border-box', width: drawerWidth },
                    }}
                >
                    {drawerContent}
                </Drawer>
                <Drawer
                    variant="permanent"
                    sx={{
                        display: { xs: 'none', sm: 'block' },
                        '& .MuiDrawer-paper': { boxSizing: 'border-box', width: drawerWidth },
                    }}
                    open
                >
                    {drawerContent}
                </Drawer>
            </Box>

            {/* Main Content */}
            <Box
                component="main"
                onDragEnter={currentChat ? handleDragEnter : undefined}
                onDragLeave={currentChat ? handleDragLeave : undefined}
                onDragOver={currentChat ? handleDragOver : undefined}
                onDrop={currentChat ? handleDrop : undefined}
                sx={{
                    flexGrow: 1,
                    p: 3,
                    width: { sm: `calc(100% - ${drawerWidth}px)` },
                    position: 'relative'
                }}
            >
                <Toolbar />
                
                {loading ? (
                    <Box display="flex" justifyContent="center" mt={4}>
                        <CircularProgress />
                    </Box>
                ) : currentChat ? (
                    <Box>
                        {/* Chat Header */}
                        <Paper sx={{ p: 2, mb: 3 }}>
                            <Box display="flex" justifyContent="space-between" alignItems="center">
                                <Box>
                                    <Typography variant="h5" gutterBottom>
                                        {currentChat.chat_name}
                                    </Typography>
                                    <Typography variant="body2" color="text.secondary">
                                        {currentChat.cv_count} CVs uploaded
                                    </Typography>
                                </Box>
                                
                                <Box sx={{ display: 'flex', gap: 2, alignItems: 'center' }}>
                                    <Button
                                        variant="outlined"
                                        component="label"
                                        startIcon={<UploadIcon />}
                                        disabled={uploadLoading}
                                    >
                                        Upload CV
                                        <input
                                            type="file"
                                            hidden
                                            accept=".pdf,.docx"
                                            onChange={handleFileUpload}
                                        />
                                    </Button>
                                    
                                    {uploadLoading && (
                                        <CircularProgress size={24} />
                                    )}
                                </Box>
                            </Box>
                        </Paper>

                        {/* CVs Grid */}
                        <Grid container spacing={3}>
                            {currentChat.cvs && currentChat.cvs.map((cv) => (
                                <Grid item xs={12} md={6} lg={4} key={cv.cv_id}>
                                    <Card>
                                        <CardContent>
                                            <Box display="flex" alignItems="center" mb={2}>
                                                <CVIcon sx={{ mr: 1 }} />
                                                <Typography variant="h6" noWrap>
                                                    {cv.filename}
                                                </Typography>
                                            </Box>
                                            
                                            <Typography variant="body2" color="text.secondary" gutterBottom>
                                                Uploaded: {new Date(cv.uploaded_at).toLocaleString()}
                                            </Typography>
                                            
                                            {renderSkills(cv.skills)}
                                            
                                            {cv.similar_cvs && cv.similar_cvs.length > 0 && (
                                                <Box sx={{ mt: 2 }}>
                                                    <Typography variant="subtitle2" gutterBottom>
                                                        Similar CVs: {cv.similar_cvs.length}
                                                    </Typography>
                                                </Box>
                                            )}
                                        </CardContent>
                                    </Card>
                                </Grid>
                            ))}
                        </Grid>

                        {(!currentChat.cvs || currentChat.cvs.length === 0) && (
                            <Paper
                                onDragEnter={handleDragEnter}
                                onDragLeave={handleDragLeave}
                                onDragOver={handleDragOver}
                                onDrop={handleDrop}
                                sx={{
                                    border: dragActive ? '2px dashed #00FFFF' : '2px dashed #2A2A2A',
                                    borderRadius: 2,
                                    background: dragActive 
                                        ? 'linear-gradient(135deg, rgba(0, 191, 255, 0.1) 0%, rgba(0, 255, 255, 0.05) 100%)' 
                                        : '#121212',
                                    transition: 'all 0.3s ease',
                                    cursor: 'pointer',
                                    boxShadow: dragActive 
                                        ? '0 8px 32px rgba(0, 191, 255, 0.3), 0 0 40px rgba(0, 255, 255, 0.2)' 
                                        : '0 4px 12px rgba(0, 0, 0, 0.5)',
                                    '&:hover': {
                                        borderColor: '#00BFFF',
                                        background: 'rgba(0, 191, 255, 0.05)',
                                        boxShadow: '0 4px 20px rgba(0, 191, 255, 0.3), 0 0 20px rgba(0, 255, 255, 0.1)'
                                    }
                                }}
                            >
                                <Box 
                                    display="flex" 
                                    flexDirection="column" 
                                    alignItems="center" 
                                    justifyContent="center" 
                                    minHeight="300px"
                                    p={4}
                                >
                                    <UploadIcon sx={{ 
                                        fontSize: 64, 
                                        color: dragActive ? '#00FFFF' : '#00BFFF', 
                                        mb: 2,
                                        transition: 'all 0.3s ease',
                                        filter: dragActive 
                                            ? 'drop-shadow(0 0 15px rgba(0, 255, 255, 0.8))' 
                                            : 'drop-shadow(0 0 8px rgba(0, 191, 255, 0.4))'
                                    }} />
                                    <Typography 
                                        variant="h6" 
                                        color={dragActive ? '#00FFFF' : '#00BFFF'} 
                                        gutterBottom
                                        sx={{ 
                                            transition: 'all 0.3s ease',
                                            fontWeight: dragActive ? 600 : 500,
                                            letterSpacing: '0.05em',
                                            textShadow: dragActive 
                                                ? '0 0 12px rgba(0, 255, 255, 0.6)' 
                                                : '0 0 5px rgba(0, 191, 255, 0.3)'
                                        }}
                                    >
                                        {dragActive ? 'Drop your CV here' : 'No CVs uploaded yet'}
                                    </Typography>
                                    <Typography variant="body2" color="text.secondary" textAlign="center">
                                        {dragActive 
                                            ? 'Release to upload your CV' 
                                            : 'Drag & drop your CV here or use the upload button above'
                                        }
                                    </Typography>
                                    <Typography variant="caption" color="text.secondary" sx={{ mt: 1 }}>
                                        Supports PDF and DOCX files
                                    </Typography>
                                </Box>
                            </Paper>
                        )}
                    </Box>
                ) : (
                    <Box 
                        display="flex" 
                        flexDirection="column" 
                        alignItems="center" 
                        justifyContent="center" 
                        minHeight="400px"
                    >
                        <ChatIcon sx={{ fontSize: 64, color: 'text.secondary', mb: 2 }} />
                        <Typography variant="h6" color="text.secondary" gutterBottom>
                            Select a chat to get started
                        </Typography>
                        <Typography variant="body2" color="text.secondary">
                            Create a new chat or select an existing one from the sidebar
                        </Typography>
                    </Box>
                )}
            </Box>

            {/* Floating Action Button for Mobile */}
            <Fab
                color="primary"
                aria-label="add"
                sx={{
                    position: 'fixed',
                    bottom: 16,
                    right: 16,
                    display: { sm: 'none' }
                }}
                onClick={() => setNewChatDialog(true)}
            >
                <AddIcon />
            </Fab>

            {/* Dialogs */}
            <Dialog open={newChatDialog} onClose={() => setNewChatDialog(false)} maxWidth="sm" fullWidth>
                <DialogTitle>Create New Chat</DialogTitle>
                <DialogContent>
                    <TextField
                        autoFocus
                        margin="dense"
                        label="Chat Name"
                        fullWidth
                        variant="outlined"
                        value={newChatName}
                        onChange={(e) => setNewChatName(e.target.value)}
                        onKeyPress={(e) => e.key === 'Enter' && createNewChat()}
                    />
                </DialogContent>
                <DialogActions>
                    <Button onClick={() => setNewChatDialog(false)}>Cancel</Button>
                    <Button onClick={createNewChat} variant="contained">Create</Button>
                </DialogActions>
            </Dialog>



            <Dialog 
                open={renameChatDialog} 
                onClose={() => setRenameChatDialog(false)} 
                maxWidth="sm" 
                fullWidth
                disablePortal
                sx={{ zIndex: 1400 }}
            >
                <DialogTitle>Rename Chat</DialogTitle>
                <DialogContent>
                    <TextField
                        autoFocus
                        margin="dense"
                        label="New Chat Name"
                        fullWidth
                        variant="outlined"
                        value={renameValue}
                        onChange={(e) => setRenameValue(e.target.value)}
                        onKeyPress={(e) => e.key === 'Enter' && renameChat()}
                    />
                </DialogContent>
                <DialogActions>
                    <Button onClick={() => setRenameChatDialog(false)}>Cancel</Button>
                    <Button onClick={renameChat} variant="contained">Rename</Button>
                </DialogActions>
            </Dialog>

            {/* Context Menu */}
            <Menu
                anchorEl={chatMenuAnchor}
                open={Boolean(chatMenuAnchor)}
                onClose={handleChatMenuClose}
            >
                <MenuItem onClick={openRenameDialog}>
                    <EditIcon sx={{ mr: 1 }} />
                    Rename
                </MenuItem>
                <MenuItem onClick={confirmDeleteChat}>
                    <DeleteIcon sx={{ mr: 1 }} />
                    Delete
                </MenuItem>
            </Menu>

            {/* Loading Backdrop */}
            <Backdrop open={uploadLoading} sx={{ zIndex: (theme) => theme.zIndex.drawer + 1 }}>
                <CircularProgress color="inherit" />
            </Backdrop>

            {/* Cyber Drag Overlay */}
            {dragActive && currentChat && (
                <Box
                    sx={{
                        position: 'fixed',
                        top: 0,
                        left: 0,
                        right: 0,
                        bottom: 0,
                        background: 'rgba(0, 191, 255, 0.1)',
                        backdropFilter: 'blur(10px)',
                        zIndex: 9999,
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        pointerEvents: 'none'
                    }}
                >
                    <Paper
                        elevation={20}
                        sx={{
                            p: 4,
                            textAlign: 'center',
                            border: '2px dashed #00FFFF',
                            background: 'linear-gradient(145deg, #121212 0%, #1C1C1C 100%)',
                            borderRadius: '8px',
                            boxShadow: '0 16px 48px rgba(0, 0, 0, 0.8), 0 0 40px rgba(0, 191, 255, 0.4), 0 0 60px rgba(0, 255, 255, 0.2)',
                            minWidth: '400px'
                        }}
                    >
                        <UploadIcon sx={{ 
                            fontSize: 80, 
                            color: '#00FFFF', 
                            mb: 2,
                            filter: 'drop-shadow(0 0 20px rgba(0, 255, 255, 0.8))'
                        }} />
                        <Typography variant="h4" sx={{ 
                            color: '#FFFFFF', 
                            fontWeight: 600,
                            letterSpacing: '0.1em',
                            mb: 2,
                            textShadow: '0 0 10px rgba(0, 255, 255, 0.4)'
                        }}>
                            DROP CV TO UPLOAD
                        </Typography>
                        <Typography variant="h6" sx={{
                            color: '#B0B0B0',
                            fontWeight: 400,
                            letterSpacing: '0.05em'
                        }}>
                            Release to add CV to "{currentChat?.chat_name}"
                        </Typography>
                    </Paper>
                </Box>
            )}

            {/* Snackbar */}
            <Snackbar
                open={snackbar.open}
                autoHideDuration={6000}
                onClose={() => setSnackbar({ ...snackbar, open: false })}
            >
                <Alert severity={snackbar.severity} onClose={() => setSnackbar({ ...snackbar, open: false })}>
                    {snackbar.message}
                </Alert>
            </Snackbar>
            </Box>
        </ThemeProvider>
    );
};

export default ChatCVInterface;