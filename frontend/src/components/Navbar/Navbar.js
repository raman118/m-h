import React, { useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import {
  AppBar,
  Toolbar,
  Typography,
  Box,
  Button,
  IconButton,
  Menu,
  MenuItem,
  Chip,
  useTheme,
  alpha,
} from '@mui/material';
import {
  Search as SearchIcon,
  Security as SecurityIcon,
  Dashboard as DashboardIcon,
  Store as StoreIcon,
  Info as InfoIcon,
  Menu as MenuIcon,
} from '@mui/icons-material';

const Navbar = () => {
  const theme = useTheme();
  const location = useLocation();
  const [anchorEl, setAnchorEl] = useState(null);

  const handleMenuOpen = (event) => {
    setAnchorEl(event.currentTarget);
  };

  const handleMenuClose = () => {
    setAnchorEl(null);
  };

  const navItems = [
    { path: '/', label: 'Home', icon: <StoreIcon /> },
    { path: '/products', label: 'Products', icon: <SearchIcon /> },
    { path: '/trust-dashboard', label: 'Trust Dashboard', icon: <DashboardIcon /> },
    { path: '/about', label: 'About', icon: <InfoIcon /> },
  ];

  const isActiveRoute = (path) => {
    return location.pathname === path;
  };

  return (
    <AppBar 
      position="fixed" 
      elevation={0}
      sx={{
        backgroundColor: 'background.paper',
        borderBottom: `1px solid ${alpha(theme.palette.divider, 0.1)}`,
        backdropFilter: 'blur(10px)',
      }}
    >
      <Toolbar sx={{ px: { xs: 2, md: 4 } }}>
        {/* Logo and Brand */}
        <Box 
          component={Link} 
          to="/" 
          sx={{ 
            display: 'flex', 
            alignItems: 'center', 
            textDecoration: 'none',
            mr: 4
          }}
        >
          <SecurityIcon 
            sx={{ 
              color: 'primary.main', 
              fontSize: 32, 
              mr: 1 
            }} 
          />
          <Box>
            <Typography 
              variant="h6" 
              sx={{ 
                color: 'text.primary',
                fontWeight: 700,
                letterSpacing: '-0.02em'
              }}
            >
              Bharat Trust Engine
            </Typography>
            <Typography 
              variant="caption" 
              sx={{ 
                color: 'text.secondary',
                display: 'block',
                lineHeight: 1,
                mt: -0.5
              }}
            >
              Powered by AI
            </Typography>
          </Box>
        </Box>

        {/* Trust Score Badge */}
        <Chip
          label="Live Trust Scoring"
          color="primary"
          size="small"
          sx={{
            fontWeight: 500,
            mr: 2,
            display: { xs: 'none', sm: 'inline-flex' }
          }}
        />

        {/* Spacer */}
        <Box sx={{ flexGrow: 1 }} />

        {/* Desktop Navigation */}
        <Box sx={{ display: { xs: 'none', md: 'flex' }, gap: 1 }}>
          {navItems.map((item) => (
            <Button
              key={item.path}
              component={Link}
              to={item.path}
              startIcon={item.icon}
              sx={{
                color: isActiveRoute(item.path) ? 'primary.main' : 'text.secondary',
                backgroundColor: isActiveRoute(item.path) 
                  ? alpha(theme.palette.primary.main, 0.1) 
                  : 'transparent',
                fontWeight: 500,
                px: 3,
                py: 1,
                '&:hover': {
                  backgroundColor: alpha(theme.palette.primary.main, 0.05),
                  color: 'primary.main',
                },
              }}
            >
              {item.label}
            </Button>
          ))}
        </Box>

        {/* Mobile Menu */}
        <Box sx={{ display: { xs: 'flex', md: 'none' } }}>
          <IconButton
            edge="start"
            color="inherit"
            aria-label="menu"
            onClick={handleMenuOpen}
            sx={{ color: 'text.primary' }}
          >
            <MenuIcon />
          </IconButton>
          <Menu
            anchorEl={anchorEl}
            open={Boolean(anchorEl)}
            onClose={handleMenuClose}
            PaperProps={{
              sx: {
                mt: 1,
                minWidth: 200,
                boxShadow: theme.shadows[8],
                borderRadius: 2,
              }
            }}
          >
            {navItems.map((item) => (
              <MenuItem
                key={item.path}
                component={Link}
                to={item.path}
                onClick={handleMenuClose}
                sx={{
                  color: isActiveRoute(item.path) ? 'primary.main' : 'text.primary',
                  backgroundColor: isActiveRoute(item.path) 
                    ? alpha(theme.palette.primary.main, 0.05) 
                    : 'transparent',
                  fontWeight: isActiveRoute(item.path) ? 600 : 400,
                  py: 1.5,
                  px: 2,
                }}
              >
                <Box sx={{ mr: 2, display: 'flex' }}>
                  {item.icon}
                </Box>
                {item.label}
              </MenuItem>
            ))}
          </Menu>
        </Box>

        {/* Demo Badge */}
        <Chip
          label="DEMO"
          size="small"
          sx={{
            ml: 2,
            backgroundColor: 'warning.main',
            color: 'warning.contrastText',
            fontWeight: 600,
            fontSize: '0.75rem',
          }}
        />
      </Toolbar>
    </AppBar>
  );
};

export default Navbar;