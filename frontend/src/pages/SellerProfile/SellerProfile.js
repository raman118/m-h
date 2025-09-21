import React from 'react';
import { useParams } from 'react-router-dom';
import {
  Box,
  Container,
  Typography,
  Grid,
  Card,
  CardContent,
  Chip,
  Avatar,
} from '@mui/material';
import {
  Store as StoreIcon,
  Verified as VerifiedIcon,
} from '@mui/icons-material';

const SellerProfile = () => {
  const { sellerId } = useParams();

  // Mock seller data
  const seller = {
    id: sellerId,
    name: 'Ethnic Fashion Store',
    businessName: 'Ethnic Fashion Pvt Ltd',
    trustLevel: 'high_trust',
    rating: 4.6,
    totalProducts: 245,
    totalOrders: 15243,
    joinedDate: '2022-03-15',
  };

  return (
    <Container maxWidth="lg" sx={{ py: 4 }}>
      <Card sx={{ mb: 4 }}>
        <CardContent sx={{ p: 4 }}>
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 3, mb: 3 }}>
            <Avatar sx={{ width: 80, height: 80, bgcolor: 'primary.main' }}>
              <StoreIcon sx={{ fontSize: 40 }} />
            </Avatar>
            <Box>
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 1 }}>
                <Typography variant="h4" sx={{ fontWeight: 700 }}>
                  {seller.name}
                </Typography>
                <VerifiedIcon sx={{ color: 'success.main' }} />
              </Box>
              <Typography variant="body1" color="text.secondary" sx={{ mb: 2 }}>
                {seller.businessName}
              </Typography>
              <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
                <Chip label="Verified Seller" color="success" />
                <Chip label={`${seller.totalProducts} Products`} variant="outlined" />
                <Chip label={`${seller.totalOrders.toLocaleString()} Orders`} variant="outlined" />
              </Box>
            </Box>
          </Box>
        </CardContent>
      </Card>

      <Typography variant="h5" sx={{ mb: 3, fontWeight: 600 }}>
        Seller Products
      </Typography>
      
      <Typography variant="body1" color="text.secondary">
        Product listings for this seller would appear here.
      </Typography>
    </Container>
  );
};

export default SellerProfile;