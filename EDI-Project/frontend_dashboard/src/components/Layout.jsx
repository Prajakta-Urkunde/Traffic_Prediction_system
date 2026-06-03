import React, { useState } from 'react';
import {
  AppBar,
  Box,
  Drawer,
  IconButton,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
  Toolbar,
  Typography,
  useTheme,
  useMediaQuery,
} from '@mui/material';
import {
  Menu as MenuIcon,
  Dashboard as DashboardIcon,
  Map as MapIcon,
  Analytics as AnalyticsIcon,
  Settings as SettingsIcon,
  Traffic as TrafficIcon,
} from '@mui/icons-material';
import { useNavigate, useLocation } from 'react-router-dom';

const drawerWidth = 240;

const menuItems = [
  { text: 'Dashboard', icon: <DashboardIcon />, path: '/dashboard' },
  { text: 'Map View', icon: <MapIcon />, path: '/map' },
  { text: 'Analytics', icon: <AnalyticsIcon />, path: '/analytics' },
  { text: 'Settings', icon: <SettingsIcon />, path: '/settings' },
];

function Layout({ children }) {
  const theme = useTheme();
  const isMobile = useMediaQuery(theme.breakpoints.down('md'));
  const [mobileOpen, setMobileOpen] = useState(false);
  const navigate = useNavigate();
  const location = useLocation();

  const handleDrawerToggle = () => {
    setMobileOpen(!mobileOpen);
  };

  const handleMenuItemClick = (path) => {
    navigate(path);
    if (isMobile) {
      setMobileOpen(false);
    }
  };

  const drawer = (
    <div>
      <Toolbar>
        <Typography variant="h6" noWrap component="div">
          🚦 Traffic Platform
        </Typography>
      </Toolbar>
      <List>
        {menuItems.map((item) => (
          <ListItem
            button
            key={item.text}
            selected={location.pathname === item.path}
            onClick={() => handleMenuItemClick(item.path)}
            sx={{
              '&.Mui-selected': {
                backgroundColor: theme.palette.primary.main,
                color: theme.palette.primary.contrastText,
                '&:hover': {
                  backgroundColor: theme.palette.primary.dark,
                },
              },
            }}
          >
            <ListItemIcon sx={{ color: 'inherit' }}>
              {item.icon}
            </ListItemIcon>
            <ListItemText primary={item.text} />
          </ListItem>
        ))}
      </List>
    </div>
  );

  return (
    <Box className="app-container" sx={{ display: 'flex', minHeight: '100vh', backgroundColor: '#f5f5f5' }}>
      {/* Sidebar - Fixed Width */}
      <Box 
        className="sidebar-container"
        sx={{
          width: { xs: '100%', md: '250px' },
          flexShrink: 0,
          backgroundColor: '#001529',
          borderRight: '1px solid #333',
          display: { xs: 'none', md: 'flex' },
          flexDirection: 'column',
          position: { md: 'relative' },
          position: { xs: 'fixed', md: 'relative' },
          top: { xs: 0, md: 'auto' },
          left: { xs: 0, md: 'auto' },
          height: { xs: '100vh', md: 'auto' },
          zIndex: { xs: 1200, md: 1 },
        }}
      >
        {/* Sidebar Header */}
        <Box sx={{ 
          padding: '16px', 
          borderBottom: '1px solid #333',
          backgroundColor: 'rgba(255, 255, 255, 0.05)'
        }}>
          <Typography 
            variant="h6" 
            sx={{ 
              color: 'white', 
              fontWeight: 600,
              display: 'flex',
              alignItems: 'center',
              gap: 1
            }}
          >
            🚦 Traffic Platform
          </Typography>
        </Box>
        
        {/* Sidebar Menu */}
        <Box sx={{ flexGrow: 1, overflowY: 'auto', padding: '8px' }}>
          {menuItems.map((item) => (
            <Box
              key={item.text}
              onClick={() => handleMenuItemClick(item.path)}
              className={`menu-item ${location.pathname === item.path ? 'active' : ''}`}
              sx={{
                display: 'flex',
                alignItems: 'center',
                padding: '12px 16px',
                marginBottom: '4px',
                borderRadius: '8px',
                cursor: 'pointer',
                color: location.pathname === item.path ? '#fff' : 'rgba(255, 255, 255, 0.7)',
                backgroundColor: location.pathname === item.path ? 'rgba(25, 118, 210, 0.8)' : 'transparent',
                textDecoration: 'none',
                transition: 'all 0.2s ease',
                '&:hover': {
                  backgroundColor: 'rgba(255, 255, 255, 0.1)',
                  color: '#fff',
                  transform: 'translateX(4px)',
                },
              }}
            >
              <Box sx={{ mr: 2, fontSize: '20px' }}>
                {item.icon}
              </Box>
              <Typography variant="body2" sx={{ fontWeight: 500 }}>
                {item.text}
              </Typography>
            </Box>
          ))}
        </Box>
      </Box>

      {/* Mobile Menu Button */}
      <Box
        sx={{
          display: { xs: 'flex', md: 'none' },
          position: 'fixed',
          top: 16,
          left: 16,
          zIndex: 1300,
        }}
      >
        <IconButton
          color="inherit"
          aria-label="open drawer"
          onClick={handleDrawerToggle}
          sx={{
            backgroundColor: 'rgba(0, 0, 0, 0.6)',
            color: 'white',
            '&:hover': {
              backgroundColor: 'rgba(0, 0, 0, 0.8)',
            },
          }}
        >
          <MenuIcon />
        </IconButton>
      </Box>

      {/* Mobile Overlay */}
      {isMobile && mobileOpen && (
        <Box
          sx={{
            position: 'fixed',
            top: 0,
            left: 0,
            right: 0,
            bottom: 0,
            backgroundColor: 'rgba(0, 0, 0, 0.5)',
            zIndex: 1100,
          }}
          onClick={handleDrawerToggle}
        />
      )}

      {/* Mobile Sidebar */}
      <Box
        className="mobile-sidebar"
        sx={{
          display: { xs: mobileOpen ? 'block' : 'none', md: 'none' },
          position: 'fixed',
          top: 0,
          left: 0,
          width: '250px',
          height: '100vh',
          backgroundColor: '#001529',
          zIndex: 1200,
          transform: mobileOpen ? 'translateX(0)' : 'translateX(-100%)',
          transition: 'transform 0.3s ease',
        }}
      >
        <Box sx={{ 
          padding: '16px', 
          borderBottom: '1px solid #333',
          backgroundColor: 'rgba(255, 255, 255, 0.05)'
        }}>
          <Typography 
            variant="h6" 
            sx={{ 
              color: 'white', 
              fontWeight: 600,
              display: 'flex',
              alignItems: 'center',
              gap: 1
            }}
          >
            🚦 Traffic Platform
          </Typography>
        </Box>
        
        <Box sx={{ flexGrow: 1, overflowY: 'auto', padding: '8px' }}>
          {menuItems.map((item) => (
            <Box
              key={item.text}
              onClick={() => handleMenuItemClick(item.path)}
              className={`menu-item ${location.pathname === item.path ? 'active' : ''}`}
              sx={{
                display: 'flex',
                alignItems: 'center',
                padding: '12px 16px',
                marginBottom: '4px',
                borderRadius: '8px',
                cursor: 'pointer',
                color: location.pathname === item.path ? '#fff' : 'rgba(255, 255, 255, 0.7)',
                backgroundColor: location.pathname === item.path ? 'rgba(25, 118, 210, 0.8)' : 'transparent',
                textDecoration: 'none',
                transition: 'all 0.2s ease',
                '&:hover': {
                  backgroundColor: 'rgba(255, 255, 255, 0.1)',
                  color: '#fff',
                  transform: 'translateX(4px)',
                },
              }}
            >
              <Box sx={{ mr: 2, fontSize: '20px' }}>
                {item.icon}
              </Box>
              <Typography variant="body2" sx={{ fontWeight: 500 }}>
                {item.text}
              </Typography>
            </Box>
          ))}
        </Box>
      </Box>

      {/* Main Content Area */}
      <Box 
        className="main-content"
        sx={{
          flexGrow: 1,
          display: 'flex',
          flexDirection: 'column',
          minHeight: '100vh',
          backgroundColor: '#f5f5f5',
        }}
      >
        {/* Top Navigation Bar */}
        <Box
          className="top-navbar"
          sx={{
            backgroundColor: '#fff',
            borderBottom: '1px solid #e0e0e0',
            padding: '16px 24px',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            boxShadow: '0 2px 8px rgba(0, 0, 0, 0.1)',
            position: 'sticky',
            top: 0,
            zIndex: 100,
          }}
        >
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
            <Typography 
              variant="h5" 
              sx={{ 
                fontWeight: 600, 
                color: '#262626',
                display: { xs: 'none', md: 'flex' }
              }}
            >
              Intelligent Traffic Violation Prediction Platform
            </Typography>
            <TrafficIcon sx={{ 
              color: '#1976d2', 
              fontSize: 28,
              display: { xs: 'flex', md: 'none' }
            }} />
          </Box>
          
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
            <Typography 
              variant="body2" 
              sx={{ 
                color: '#8c8c8c',
                fontSize: '14px'
              }}
            >
              Real-time Traffic Monitoring
            </Typography>
          </Box>
        </Box>

        {/* Page Content */}
        <Box 
          className="page-content"
          sx={{
            flexGrow: 1,
            padding: '24px',
            overflow: 'auto',
            backgroundColor: '#f5f5f5',
          }}
        >
          {children}
        </Box>
      </Box>
    </Box>
  );
}

export default Layout;
