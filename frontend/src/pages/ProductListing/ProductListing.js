import React, { useState, useMemo } from 'react';
import {
  Box,
  Container,
  Typography,
  Grid,
  Card,
  CardContent,
  TextField,
  Select,
  MenuItem,
  FormControl,
  InputLabel,
  Chip,
  Button,
  InputAdornment,
  Slider,
  Paper,
  Divider,
} from '@mui/material';
import {
  Search as SearchIcon,
  FilterList as FilterIcon,
  Sort as SortIcon,
  Star as StarIcon,
} from '@mui/icons-material';

import TrustScore from '../../components/TrustScore/TrustScore';

// Mock product data
const mockProducts = [
  {
    id: 1,
    title: 'Premium Cotton Kurta Set',
    description: 'Elegant cotton kurta with matching dupatta, perfect for festivals and special occasions.',
    price: 1299,
    originalPrice: 1999,
    trustScore: 87,
    category: 'Fashion',
    subcategory: 'Ethnic Wear',
    seller: { id: 'seller_001', name: 'Ethnic Fashion Store', trustLevel: 'high_trust' },
    rating: 4.5,
    reviews: 1247,
    image: '/api/placeholder/300/300',
    tags: ['Premium Quality', 'Fast Delivery', 'Easy Returns'],
  },
  {
    id: 2,
    title: 'Wireless Bluetooth Earbuds',
    description: 'High-quality wireless earbuds with noise cancellation and 24-hour battery life.',
    price: 899,
    originalPrice: 1499,
    trustScore: 92,
    category: 'Electronics',
    subcategory: 'Audio',
    seller: { id: 'seller_002', name: 'TechGadgets Pro', trustLevel: 'high_trust' },
    rating: 4.7,
    reviews: 2134,
    image: '/api/placeholder/300/300',
    tags: ['Verified Seller', 'Warranty Included'],
  },
  {
    id: 3,
    title: 'Handcrafted Jewelry Set',
    description: 'Beautiful handmade jewelry set with traditional Indian designs.',
    price: 599,
    originalPrice: 999,
    trustScore: 45,
    category: 'Jewelry',
    subcategory: 'Traditional',
    seller: { id: 'seller_003', name: 'QuickSell Mart', trustLevel: 'low_trust' },
    rating: 3.2,
    reviews: 23,
    image: '/api/placeholder/300/300',
    tags: ['Limited Stock'],
  },
  {
    id: 4,
    title: 'Smart Fitness Watch',
    description: 'Advanced fitness tracker with heart rate monitoring and GPS.',
    price: 2499,
    originalPrice: 3999,
    trustScore: 78,
    category: 'Electronics',
    subcategory: 'Wearables',
    seller: { id: 'seller_004', name: 'Fitness Zone', trustLevel: 'medium_trust' },
    rating: 4.2,
    reviews: 856,
    image: '/api/placeholder/300/300',
    tags: ['Trending', 'Health & Fitness'],
  },
  {
    id: 5,
    title: 'Organic Skincare Set',
    description: 'Natural and organic skincare products for glowing skin.',
    price: 799,
    originalPrice: 1299,
    trustScore: 89,
    category: 'Beauty',
    subcategory: 'Skincare',
    seller: { id: 'seller_005', name: 'Natural Beauty Co', trustLevel: 'high_trust' },
    rating: 4.6,
    reviews: 534,
    image: '/api/placeholder/300/300',
    tags: ['Organic', 'Cruelty-Free', 'Dermatologist Tested'],
  },
  {
    id: 6,
    title: 'Laptop Backpack',
    description: 'Durable laptop backpack with multiple compartments and USB charging port.',
    price: 1199,
    originalPrice: 1799,
    trustScore: 72,
    category: 'Accessories',
    subcategory: 'Bags',
    seller: { id: 'seller_006', name: 'Travel Gear Plus', trustLevel: 'medium_trust' },
    rating: 4.1,
    reviews: 342,
    image: '/api/placeholder/300/300',
    tags: ['Water Resistant', 'Anti-Theft'],
  },
];

const ProductListing = () => {
  const [searchTerm, setSearchTerm] = useState('');
  const [sortBy, setSortBy] = useState('trustScore');
  const [categoryFilter, setCategoryFilter] = useState('');
  const [priceRange, setPriceRange] = useState([0, 5000]);
  const [minTrustScore, setMinTrustScore] = useState(0);

  const categories = ['Fashion', 'Electronics', 'Jewelry', 'Beauty', 'Accessories'];

  const filteredProducts = useMemo(() => {
    let filtered = mockProducts.filter(product => {
      const matchesSearch = product.title.toLowerCase().includes(searchTerm.toLowerCase()) ||
                          product.description.toLowerCase().includes(searchTerm.toLowerCase());
      const matchesCategory = !categoryFilter || product.category === categoryFilter;
      const matchesPrice = product.price >= priceRange[0] && product.price <= priceRange[1];
      const matchesTrust = product.trustScore >= minTrustScore;
      
      return matchesSearch && matchesCategory && matchesPrice && matchesTrust;
    });

    // Sort products
    filtered.sort((a, b) => {
      switch (sortBy) {
        case 'trustScore':
          return b.trustScore - a.trustScore;
        case 'price':
          return a.price - b.price;
        case 'rating':
          return b.rating - a.rating;
        case 'reviews':
          return b.reviews - a.reviews;
        default:
          return 0;
      }
    });

    return filtered;
  }, [searchTerm, sortBy, categoryFilter, priceRange, minTrustScore]);

  const ProductCard = ({ product }) => (
    <Card
      sx={{
        height: '100%',
        display: 'flex',
        flexDirection: 'column',
        transition: 'transform 0.2s ease-in-out, box-shadow 0.2s ease-in-out',
        cursor: 'pointer',
        '&:hover': {
          transform: 'translateY(-4px)',
          boxShadow: (theme) => theme.shadows[8],
        },
      }}
    >
      <Box
        sx={{
          position: 'relative',
          paddingTop: '75%', // 4:3 aspect ratio
          backgroundColor: 'grey.100',
          overflow: 'hidden',
        }}
      >
        <Box
          sx={{
            position: 'absolute',
            top: 12,
            right: 12,
            zIndex: 1,
          }}
        >
          <TrustScore score={product.trustScore} size="small" />
        </Box>
        <Box
          sx={{
            position: 'absolute',
            top: 0,
            left: 0,
            right: 0,
            bottom: 0,
            backgroundColor: 'grey.300',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
          }}
        >
          <Typography variant="body2" color="text.secondary">
            Product Image
          </Typography>
        </Box>
      </Box>

      <CardContent sx={{ p: 2, flexGrow: 1, display: 'flex', flexDirection: 'column' }}>
        <Typography
          variant="h6"
          sx={{
            mb: 1,
            fontWeight: 600,
            overflow: 'hidden',
            textOverflow: 'ellipsis',
            whiteSpace: 'nowrap',
          }}
        >
          {product.title}
        </Typography>

        <Typography
          variant="body2"
          color="text.secondary"
          sx={{
            mb: 2,
            overflow: 'hidden',
            textOverflow: 'ellipsis',
            display: '-webkit-box',
            WebkitLineClamp: 2,
            WebkitBoxOrient: 'vertical',
          }}
        >
          {product.description}
        </Typography>

        <Box sx={{ mb: 2 }}>
          <Typography variant="body2" color="text.secondary" sx={{ mb: 0.5 }}>
            by {product.seller.name}
          </Typography>
          <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 0.5 }}>
            {product.tags.slice(0, 2).map((tag, index) => (
              <Chip
                key={index}
                label={tag}
                size="small"
                variant="outlined"
                sx={{ fontSize: '0.75rem' }}
              />
            ))}
          </Box>
        </Box>

        <Box sx={{ mt: 'auto' }}>
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 1 }}>
            <Typography variant="h6" sx={{ fontWeight: 700, color: 'text.primary' }}>
              ₹{product.price.toLocaleString()}
            </Typography>
            <Typography
              variant="body2"
              sx={{
                textDecoration: 'line-through',
                color: 'text.secondary',
              }}
            >
              ₹{product.originalPrice.toLocaleString()}
            </Typography>
            <Chip
              label={`${Math.round(((product.originalPrice - product.price) / product.originalPrice) * 100)}% OFF`}
              size="small"
              color="success"
              sx={{ ml: 'auto', fontWeight: 600 }}
            />
          </Box>

          <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5 }}>
              <StarIcon sx={{ fontSize: 16, color: 'warning.main' }} />
              <Typography variant="body2" sx={{ fontWeight: 600 }}>
                {product.rating}
              </Typography>
              <Typography variant="caption" color="text.secondary">
                ({product.reviews.toLocaleString()})
              </Typography>
            </Box>
            <Button variant="contained" size="small" sx={{ px: 2 }}>
              Add to Cart
            </Button>
          </Box>
        </Box>
      </CardContent>
    </Card>
  );

  return (
    <Container maxWidth="xl" sx={{ py: 4 }}>
      {/* Header */}
      <Box sx={{ mb: 4 }}>
        <Typography variant="h3" sx={{ mb: 2, fontWeight: 700 }}>
          Trusted Products
        </Typography>
        <Typography variant="h6" color="text.secondary">
          Discover products with AI-powered trust scores to shop with confidence
        </Typography>
      </Box>

      <Grid container spacing={4}>
        {/* Filters Sidebar */}
        <Grid item xs={12} md={3}>
          <Paper sx={{ p: 3, position: 'sticky', top: 90 }}>
            <Typography variant="h6" sx={{ mb: 3, fontWeight: 600, display: 'flex', alignItems: 'center', gap: 1 }}>
              <FilterIcon />
              Filters
            </Typography>

            {/* Search */}
            <TextField
              fullWidth
              label="Search Products"
              variant="outlined"
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              sx={{ mb: 3 }}
              InputProps={{
                startAdornment: (
                  <InputAdornment position="start">
                    <SearchIcon />
                  </InputAdornment>
                ),
              }}
            />

            {/* Category Filter */}
            <FormControl fullWidth sx={{ mb: 3 }}>
              <InputLabel>Category</InputLabel>
              <Select
                value={categoryFilter}
                label="Category"
                onChange={(e) => setCategoryFilter(e.target.value)}
              >
                <MenuItem value="">All Categories</MenuItem>
                {categories.map((category) => (
                  <MenuItem key={category} value={category}>
                    {category}
                  </MenuItem>
                ))}
              </Select>
            </FormControl>

            {/* Price Range */}
            <Box sx={{ mb: 3 }}>
              <Typography variant="body2" sx={{ mb: 2, fontWeight: 600 }}>
                Price Range
              </Typography>
              <Slider
                value={priceRange}
                onChange={(e, newValue) => setPriceRange(newValue)}
                valueLabelDisplay="auto"
                min={0}
                max={5000}
                step={100}
                valueLabelFormat={(value) => `₹${value}`}
                sx={{ mb: 1 }}
              />
              <Box sx={{ display: 'flex', justifyContent: 'space-between' }}>
                <Typography variant="caption" color="text.secondary">
                  ₹{priceRange[0]}
                </Typography>
                <Typography variant="caption" color="text.secondary">
                  ₹{priceRange[1]}
                </Typography>
              </Box>
            </Box>

            {/* Trust Score Filter */}
            <Box sx={{ mb: 3 }}>
              <Typography variant="body2" sx={{ mb: 2, fontWeight: 600 }}>
                Minimum Trust Score
              </Typography>
              <Slider
                value={minTrustScore}
                onChange={(e, newValue) => setMinTrustScore(newValue)}
                valueLabelDisplay="auto"
                min={0}
                max={100}
                step={5}
                marks={[
                  { value: 0, label: '0' },
                  { value: 60, label: '60' },
                  { value: 80, label: '80' },
                  { value: 100, label: '100' },
                ]}
              />
            </Box>

            <Divider sx={{ my: 2 }} />

            <Button
              variant="outlined"
              fullWidth
              onClick={() => {
                setSearchTerm('');
                setCategoryFilter('');
                setPriceRange([0, 5000]);
                setMinTrustScore(0);
              }}
            >
              Clear Filters
            </Button>
          </Paper>
        </Grid>

        {/* Products Grid */}
        <Grid item xs={12} md={9}>
          {/* Sort and Results Header */}
          <Box
            sx={{
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              mb: 3,
              flexWrap: 'wrap',
              gap: 2,
            }}
          >
            <Typography variant="body1" color="text.secondary">
              Showing {filteredProducts.length} products
            </Typography>

            <FormControl sx={{ minWidth: 200 }}>
              <InputLabel>
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                  <SortIcon fontSize="small" />
                  Sort by
                </Box>
              </InputLabel>
              <Select
                value={sortBy}
                label="Sort by"
                onChange={(e) => setSortBy(e.target.value)}
              >
                <MenuItem value="trustScore">Trust Score (High to Low)</MenuItem>
                <MenuItem value="price">Price (Low to High)</MenuItem>
                <MenuItem value="rating">Rating (High to Low)</MenuItem>
                <MenuItem value="reviews">Most Reviewed</MenuItem>
              </Select>
            </FormControl>
          </Box>

          {/* Products Grid */}
          <Grid container spacing={3}>
            {filteredProducts.map((product) => (
              <Grid item xs={12} sm={6} lg={4} key={product.id}>
                <ProductCard product={product} />
              </Grid>
            ))}
          </Grid>

          {filteredProducts.length === 0 && (
            <Box
              sx={{
                textAlign: 'center',
                py: 8,
                color: 'text.secondary',
              }}
            >
              <SearchIcon sx={{ fontSize: 64, mb: 2, opacity: 0.5 }} />
              <Typography variant="h6" sx={{ mb: 1 }}>
                No products found
              </Typography>
              <Typography variant="body2">
                Try adjusting your filters or search terms
              </Typography>
            </Box>
          )}
        </Grid>
      </Grid>
    </Container>
  );
};

export default ProductListing;