/**
 * Main App Component
 */

import React, { useState } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { ThemeProvider, createTheme, CssBaseline, AppBar, Toolbar, Typography, Box, Drawer, List, ListItem, ListItemIcon, ListItemText, IconButton } from '@mui/material';
import MenuIcon from '@mui/icons-material/Menu';
import DashboardIcon from '@mui/icons-material/Dashboard';
import StorageIcon from '@mui/icons-material/Storage';
import BuildIcon from '@mui/icons-material/Build';
import GetAppIcon from '@mui/icons-material/GetApp';
import { SnackbarProvider } from 'notistack';

import Dashboard from './pages/Dashboard';
import ROMs from './pages/ROMs';
import Apps from './pages/Apps';

const drawerWidth = 240;

// Create theme
const theme = createTheme({
  palette: {
    mode: 'light',
    primary: {
      main: '#2196f3',
    },
    secondary: {
      main: '#f50057',
    },
  },
  typography: {
    fontFamily: '"Roboto", "Helvetica", "Arial", sans-serif',
  },
});

interface NavItem {
  path: string;
  label: string;
  icon: React.ReactNode;
}

const navItems: NavItem[] = [
  { path: '/', label: 'Dashboard', icon: <DashboardIcon /> },
  { path: '/roms', label: 'ROMs', icon: <StorageIcon /> },
  { path: '/apps', label: 'Apps', icon: <GetAppIcon /> },
  { path: '/flash', label: 'Flash ROM', icon: <BuildIcon /> },
];

const App: React.FC = () => {
  const [mobileOpen, setMobileOpen] = useState(false);

  const handleDrawerToggle = () => {
    setMobileOpen(!mobileOpen);
  };

  const drawer = (
    <Box onClick={handleDrawerToggle} sx={{ textAlign: 'center' }}>
      <Typography variant="h6" sx={{ my: 2, fontWeight: 'bold', color: '#2196f3' }}>
        NDM
      </Typography>
      <List>
        {navItems.map((item) => (
          <ListItem
            key={item.path}
            component="a"
            href={item.path}
            sx={{
              py: 1,
              '&:hover': {
                backgroundColor: '#f5f5f5',
              },
            }}
          >
            <ListItemIcon sx={{ minWidth: 40 }}>{item.icon}</ListItemIcon>
            <ListItemText primary={item.label} />
          </ListItem>
        ))}
      </List>
    </Box>
  );

  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <SnackbarProvider maxSnack={3}>
        <Router>
          <Box sx={{ display: 'flex', minHeight: '100vh' }}>
            {/* App Bar */}
            <AppBar sx={{ zIndex: 1300 }}>
              <Toolbar>
                <IconButton
                  color="inherit"
                  edge="start"
                  onClick={handleDrawerToggle}
                  sx={{ mr: 2, display: { md: 'none' } }}
                >
                  <MenuIcon />
                </IconButton>
                <Typography variant="h6" component="div" sx={{ flexGrow: 1, fontWeight: 'bold' }}>
                  Nothing Device Manager
                </Typography>
              </Toolbar>
            </AppBar>

            {/* Drawer Navigation */}
            <Box
              component="nav"
              sx={{
                width: { xs: drawerWidth, md: drawerWidth },
                display: { xs: 'none', md: 'block' },
                flexShrink: 0,
              }}
            >
              <Drawer
                variant="permanent"
                sx={{
                  display: { xs: 'none', md: 'block' },
                  '& .MuiDrawer-paper': { boxSizing: 'border-box', width: drawerWidth, mt: 8 },
                }}
                open
              >
                {drawer}
              </Drawer>
            </Box>

            {/* Mobile Drawer */}
            <Drawer
              variant="temporary"
              open={mobileOpen}
              onClose={handleDrawerToggle}
              sx={{
                display: { xs: 'block', md: 'none' },
                '& .MuiDrawer-paper': { boxSizing: 'border-box', width: drawerWidth },
              }}
            >
              {drawer}
            </Drawer>

            {/* Main Content */}
            <Box
              component="main"
              sx={{
                flexGrow: 1,
                p: 0,
                mt: 8,
                width: { xs: '100%', md: `calc(100% - ${drawerWidth}px)` },
                backgroundColor: '#fafafa',
              }}
            >
              <Routes>
                <Route path="/" element={<Dashboard />} />
                <Route path="/roms" element={<ROMs />} />
                <Route path="/apps" element={<Apps />} />
                <Route path="/flash" element={<div>Flash ROM page coming soon</div>} />
                <Route path="*" element={<Navigate to="/" replace />} />
              </Routes>
            </Box>
          </Box>
        </Router>
      </SnackbarProvider>
    </ThemeProvider>
  );
};

export default App;
