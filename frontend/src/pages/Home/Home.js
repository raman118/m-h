import React from 'react';
import { Link } from 'react-router-dom';
import {
  Box,
  Container,
  Typography,
  Button,
  Grid,
  Card,
  CardContent,
  Chip,
  LinearProgress,
  useTheme,
  alpha,
} from '@mui/material';
import {
  Security as SecurityIcon,
  TrendingUp as TrendingUpIcon,
  Shield as ShieldIcon,
  Psychology as PsychologyIcon,
  Speed as SpeedIcon,
  Analytics as AnalyticsIcon,
  Verified as VerifiedIcon,
  Warning as WarningIcon,
} from '@mui/icons-material';

import TrustScore from '../../components/TrustScore/TrustScore';

const Home = () => {
  const theme = useTheme();

  const features = [
    {
      icon: <PsychologyIcon />,
      title: 'AI-Powered Analysis',
      description: 'Advanced machine learning algorithms analyze product content, seller behavior, and transaction patterns to generate real-time trust scores.',
      color: theme.palette.primary.main,
    },
    {
      icon: <SpeedIcon />,
      title: 'Real-Time Scoring',
      description: 'Get instant trust assessments with <200ms response time, enabling real-time decision making for customers and platform.',
      color: theme.palette.secondary.main,
    },
    {
      icon: <ShieldIcon />,
      title: 'Fraud Detection',
      description: 'Proactive fraud detection using Isolation Forest algorithms to identify suspicious activities and protect customers.',
      color: theme.palette.error.main,
    },
    {
      icon: <AnalyticsIcon />,
      title: 'Seller Insights',
      description: 'Comprehensive analytics dashboard for sellers to understand their trust metrics and get actionable improvement recommendations.',
      color: theme.palette.success.main,
    },
  ];

  const stats = [
    { label: 'Trust Score Accuracy', value: 94, color: theme.palette.success.main },
    { label: 'Fraud Detection Rate', value: 87, color: theme.palette.warning.main },
    { label: 'Processing Speed', value: 98, color: theme.palette.primary.main },
    { label: 'Seller Satisfaction', value: 91, color: theme.palette.secondary.main },
  ];

  const demoProducts = [
    {
      id: 1,
      name: 'Premium Cotton Kurta Set',
      price: '₹1,299',
      originalPrice: '₹1,999',
      trustScore: 87,
      image: '/api/placeholder/300/300',
      seller: 'Ethnic Fashion Store',
      reviews: 1247,
      rating: 4.5,
    },
    {
      id: 2,
      name: 'Wireless Bluetooth Earbuds',
      price: '₹899',
      originalPrice: '₹1,499',
      trustScore: 92,
      image: '/api/placeholder/300/300',
      seller: 'TechGadgets Pro',
      reviews: 2134,
      rating: 4.7,
    },
    {
      id: 3,
      name: 'Handcrafted Jewelry Set',
      price: '₹599',
      originalPrice: '₹999',
      trustScore: 45,
      image: '/api/placeholder/300/300',
      seller: 'QuickSell Mart',
      reviews: 23,
      rating: 3.2,
    },
  ];

  return (
    <Box>
      {/* Hero Section */}
      <Box
        sx={{
          background: `linear-gradient(135deg, ${alpha(theme.palette.primary.main, 0.1)} 0%, ${alpha(theme.palette.secondary.main, 0.1)} 100%)`,
          py: { xs: 8, md: 12 },
        }}
      >
        <Container maxWidth="lg">
          <Grid container spacing={4} alignItems="center">
            <Grid item xs={12} md={6}>
              <Box sx={{ mb: 3 }}>
                <Chip
                  label="🚀 Live Demo - Meesho Hackathon 2025"
                  sx={{
                    backgroundColor: theme.palette.primary.main,
                    color: 'white',
                    fontWeight: 600,
                    mb: 3,
                  }}
                />
                <Typography
                  variant="h1"
                  sx={{
                    mb: 3,
                    background: `linear-gradient(135deg, ${theme.palette.primary.main} 0%, ${theme.palette.secondary.main} 100%)`,
                    backgroundClip: 'text',
                    WebkitBackgroundClip: 'text',
                    WebkitTextFillColor: 'transparent',
                    fontWeight: 800,
                  }}
                >
                  Bharat Trust Engine
                </Typography>
                <Typography
                  variant="h5"
                  sx={{
                    mb: 4,
                    color: 'text.secondary',
                    fontWeight: 400,
                    lineHeight: 1.6,
                  }}
                >
                  AI-powered trust intelligence that transforms e-commerce uncertainty into customer confidence through real-time scoring and fraud detection.
                </Typography>
                <Box sx={{ display: 'flex', gap: 2, flexWrap: 'wrap' }}>
                  <Button
                    component={Link}
                    to="/products"
                    variant="contained"
                    size="large"
                    startIcon={<SecurityIcon />}
                    sx={{ px: 4, py: 1.5 }}
                  >
                    See Trust Scores Live
                  </Button>
                  <Button
                    component={Link}
                    to="/trust-dashboard"
                    variant="outlined"
                    size="large"
                    startIcon={<AnalyticsIcon />}
                    sx={{ px: 4, py: 1.5 }}
                  >
                    View Analytics
                  </Button>
                </Box>
              </Box>
            </Grid>
            <Grid item xs={12} md={6}>
              <Box
                sx={{
                  display: 'flex',
                  justifyContent: 'center',
                  position: 'relative',
                }}
              >
                <Box
                  sx={{
                    width: 300,
                    height: 300,
                    borderRadius: '50%',
                    background: `linear-gradient(135deg, ${theme.palette.primary.main} 0%, ${theme.palette.secondary.main} 100%)`,
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    boxShadow: theme.shadows[20],
                  }}
                >
                  <SecurityIcon sx={{ fontSize: 120, color: 'white' }} />
                </Box>
              </Box>
            </Grid>
          </Grid>
        </Container>
      </Box>

      {/* Features Section */}
      <Container maxWidth="lg" sx={{ py: 8 }}>
        <Box sx={{ textAlign: 'center', mb: 6 }}>
          <Typography variant="h2" sx={{ mb: 2, fontWeight: 700 }}>
            Transforming Trust in E-commerce
          </Typography>
          <Typography variant="h6" sx={{ color: 'text.secondary', maxWidth: 600, mx: 'auto' }}>
            Our AI-powered platform provides comprehensive trust intelligence to protect customers and empower sellers.
          </Typography>
        </Box>

        <Grid container spacing={4}>
          {features.map((feature, index) => (
            <Grid item xs={12} md={6} lg={3} key={index}>
              <Card
                sx={{
                  height: '100%',
                  transition: 'transform 0.3s ease-in-out',
                  '&:hover': {
                    transform: 'translateY(-8px)',
                  },
                }}
              >
                <CardContent sx={{ p: 3, textAlign: 'center' }}>
                  <Box
                    sx={{
                      width: 60,
                      height: 60,
                      borderRadius: '50%',
                      backgroundColor: alpha(feature.color, 0.1),
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      mx: 'auto',
                      mb: 2,
                    }}
                  >
                    <Box sx={{ color: feature.color, fontSize: 28 }}>
                      {feature.icon}
                    </Box>
                  </Box>
                  <Typography variant="h6" sx={{ mb: 2, fontWeight: 600 }}>
                    {feature.title}
                  </Typography>
                  <Typography variant="body2" sx={{ color: 'text.secondary', lineHeight: 1.6 }}>
                    {feature.description}
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
          ))}
        </Grid>
      </Container>

      {/* Performance Stats */}
      <Box sx={{ backgroundColor: 'background.paper', py: 6 }}>
        <Container maxWidth="lg">
          <Box sx={{ textAlign: 'center', mb: 4 }}>
            <Typography variant="h4" sx={{ mb: 2, fontWeight: 700 }}>
              Platform Performance
            </Typography>
            <Typography variant="body1" sx={{ color: 'text.secondary' }}>
              Real-time metrics from our AI-powered trust intelligence platform
            </Typography>
          </Box>

          <Grid container spacing={4}>
            {stats.map((stat, index) => (
              <Grid item xs={12} sm={6} md={3} key={index}>
                <Card sx={{ textAlign: 'center', p: 3 }}>
                  <Typography variant="h3" sx={{ color: stat.color, fontWeight: 700, mb: 1 }}>
                    {stat.value}%
                  </Typography>
                  <Typography variant="body2" sx={{ color: 'text.secondary', mb: 2 }}>
                    {stat.label}
                  </Typography>
                  <LinearProgress
                    variant="determinate"
                    value={stat.value}
                    sx={{
                      height: 6,
                      borderRadius: 3,
                      backgroundColor: theme.palette.grey[200],
                      '& .MuiLinearProgress-bar': {
                        backgroundColor: stat.color,
                        borderRadius: 3,
                      },
                    }}
                  />
                </Card>
              </Grid>
            ))}
          </Grid>
        </Container>
      </Box>

      {/* Demo Products */}
      <Container maxWidth="lg" sx={{ py: 8 }}>
        <Box sx={{ textAlign: 'center', mb: 6 }}>
          <Typography variant="h3" sx={{ mb: 2, fontWeight: 700 }}>
            Trust Scores in Action
          </Typography>
          <Typography variant="h6" sx={{ color: 'text.secondary', maxWidth: 600, mx: 'auto' }}>
            See how our AI evaluates products and sellers in real-time to help customers make confident purchase decisions.
          </Typography>
        </Box>

        <Grid container spacing={4}>
          {demoProducts.map((product) => (
            <Grid item xs={12} md={4} key={product.id}>
              <Card
                sx={{
                  height: '100%',
                  transition: 'transform 0.3s ease-in-out',
                  cursor: 'pointer',
                  '&:hover': {
                    transform: 'translateY(-4px)',
                    boxShadow: theme.shadows[8],
                  },
                }}
              >
                <Box
                  sx={{
                    position: 'relative',
                    paddingTop: '75%', // 4:3 aspect ratio
                    backgroundColor: theme.palette.grey[100],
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
                      backgroundColor: theme.palette.grey[300],
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                    }}
                  >
                    <Typography variant="body2" sx={{ color: 'text.secondary' }}>
                      Product Image
                    </Typography>
                  </Box>
                </Box>
                <CardContent sx={{ p: 2 }}>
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
                    {product.name}
                  </Typography>
                  <Typography variant="body2" sx={{ color: 'text.secondary', mb: 2 }}>
                    by {product.seller}
                  </Typography>
                  <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 2 }}>
                    <Typography variant="h6" sx={{ fontWeight: 700, color: 'text.primary' }}>
                      {product.price}
                    </Typography>
                    <Typography
                      variant="body2"
                      sx={{
                        textDecoration: 'line-through',
                        color: 'text.secondary',
                      }}
                    >
                      {product.originalPrice}
                    </Typography>
                  </Box>
                  <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                    <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5 }}>
                      <Typography variant="body2" sx={{ fontWeight: 600 }}>
                        {product.rating}
                      </Typography>
                      <Typography variant="caption" sx={{ color: 'text.secondary' }}>
                        ({product.reviews} reviews)
                      </Typography>
                    </Box>
                    {product.trustScore >= 80 && <VerifiedIcon sx={{ color: 'success.main', fontSize: 20 }} />}
                    {product.trustScore < 60 && <WarningIcon sx={{ color: 'error.main', fontSize: 20 }} />}
                  </Box>
                </CardContent>
              </Card>
            </Grid>
          ))}
        </Grid>

        <Box sx={{ textAlign: 'center', mt: 6 }}>
          <Button
            component={Link}
            to="/products"
            variant="contained"
            size="large"
            endIcon={<TrendingUpIcon />}
          >
            View All Products with Trust Scores
          </Button>
        </Box>
      </Container>

      {/* CTA Section */}
      <Box
        sx={{
          background: `linear-gradient(135deg, ${theme.palette.primary.main} 0%, ${theme.palette.secondary.main} 100%)`,
          py: 8,
          color: 'white',
        }}
      >
        <Container maxWidth="md" sx={{ textAlign: 'center' }}>
          <Typography variant="h3" sx={{ mb: 3, fontWeight: 700 }}>
            Ready to Experience Trust Intelligence?
          </Typography>
          <Typography variant="h6" sx={{ mb: 4, opacity: 0.9 }}>
            Explore our live demo and see how AI-powered trust scoring transforms the e-commerce experience.
          </Typography>
          <Box sx={{ display: 'flex', gap: 2, justifyContent: 'center', flexWrap: 'wrap' }}>
            <Button
              component={Link}
              to="/products"
              variant="contained"
              size="large"
              sx={{
                backgroundColor: 'white',
                color: 'primary.main',
                '&:hover': {
                  backgroundColor: alpha('#fff', 0.9),
                },
              }}
            >
              Explore Products
            </Button>
            <Button
              component={Link}
              to="/about"
              variant="outlined"
              size="large"
              sx={{
                borderColor: 'white',
                color: 'white',
                '&:hover': {
                  borderColor: 'white',
                  backgroundColor: alpha('#fff', 0.1),
                },
              }}
            >
              Learn More
            </Button>
          </Box>
        </Container>
      </Box>
    </Box>
  );
};

export default Home;