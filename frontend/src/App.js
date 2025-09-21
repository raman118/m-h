import React from 'react';
import { Routes, Route } from 'react-router-dom';
import { Box } from '@mui/material';

// Components
import Navbar from './components/Navbar/Navbar';
import Home from './pages/Home/Home';
import ProductListing from './pages/ProductListing/ProductListing';
import ProductDetail from './pages/ProductDetail/ProductDetail';
import SellerProfile from './pages/SellerProfile/SellerProfile';
import TrustDashboard from './pages/TrustDashboard/TrustDashboard';
import About from './pages/About/About';

function App() {
  return (
    <Box sx={{ 
      minHeight: '100vh',
      display: 'flex',
      flexDirection: 'column',
      backgroundColor: 'background.default'
    }}>
      <Navbar />
      
      <Box component="main" sx={{ flexGrow: 1, paddingTop: '64px' }}>
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/products" element={<ProductListing />} />
          <Route path="/products/:productId" element={<ProductDetail />} />
          <Route path="/sellers/:sellerId" element={<SellerProfile />} />
          <Route path="/trust-dashboard" element={<TrustDashboard />} />
          <Route path="/about" element={<About />} />
        </Routes>
      </Box>
    </Box>
  );
}

export default App;