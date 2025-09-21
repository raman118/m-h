import React from 'react';
import { useParams } from 'react-router-dom';
import {
  Box,
  Container,
  Typography,
  Grid,
  Card,
  CardContent,
  Button,
  Chip,
  Divider,
  Rating,
} from '@mui/material';
import TrustScore from '../../components/TrustScore/TrustScore';

const ProductDetail = () => {
  const { productId } = useParams();

  // Mock product data (in real app, fetch based on productId)
  const product = {
    id: productId,
    title: 'Premium Cotton Kurta Set',
    description: 'Elegant cotton kurta with matching dupatta, perfect for festivals and special occasions. Made from premium quality cotton with intricate embroidery work.',
    price: 1299,
    originalPrice: 1999,
    trustScore: 87,
    seller: { name: 'Ethnic Fashion Store', trustLevel: 'high_trust' },
    rating: 4.5,
    reviews: 1247,
  };

  return (
    <Container maxWidth="lg" sx={{ py: 4 }}>
      <Grid container spacing={4}>
        <Grid item xs={12} md={6}>
          <Card>
            <Box
              sx={{
                height: 400,
                backgroundColor: 'grey.200',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
              }}
            >
              <Typography variant="h6" color="text.secondary">
                Product Image
              </Typography>
            </Box>
          </Card>
        </Grid>
        
        <Grid item xs={12} md={6}>
          <Box sx={{ mb: 2 }}>
            <TrustScore score={product.trustScore} size="large" showDetails />
          </Box>
          
          <Typography variant="h4" sx={{ mb: 2, fontWeight: 700 }}>
            {product.title}
          </Typography>
          
          <Typography variant="body1" sx={{ mb: 3, color: 'text.secondary' }}>
            {product.description}
          </Typography>
          
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 2, mb: 3 }}>
            <Typography variant="h4" sx={{ fontWeight: 700, color: 'primary.main' }}>
              ₹{product.price.toLocaleString()}
            </Typography>
            <Typography
              variant="h6"
              sx={{ textDecoration: 'line-through', color: 'text.secondary' }}
            >
              ₹{product.originalPrice.toLocaleString()}
            </Typography>
            <Chip
              label={`${Math.round(((product.originalPrice - product.price) / product.originalPrice) * 100)}% OFF`}
              color="success"
              sx={{ fontWeight: 600 }}
            />
          </Box>
          
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 3 }}>
            <Rating value={product.rating} precision={0.1} readOnly />
            <Typography variant="body2" sx={{ fontWeight: 600 }}>
              {product.rating}
            </Typography>
            <Typography variant="body2" color="text.secondary">
              ({product.reviews.toLocaleString()} reviews)
            </Typography>
          </Box>
          
          <Typography variant="body2" sx={{ mb: 3 }}>
            Sold by: <strong>{product.seller.name}</strong>
          </Typography>
          
          <Button
            variant="contained"
            size="large"
            fullWidth
            sx={{ mb: 2, py: 1.5 }}
          >
            Add to Cart
          </Button>
          
          <Button
            variant="outlined"
            size="large"
            fullWidth
            sx={{ py: 1.5 }}
          >
            Buy Now
          </Button>
        </Grid>
      </Grid>
    </Container>
  );
};

export default ProductDetail;