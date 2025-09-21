import React from 'react';
import {
  Box,
  Container,
  Typography,
  Grid,
  Card,
  CardContent,
  Chip,
} from '@mui/material';
import {
  Psychology as PsychologyIcon,
  Speed as SpeedIcon,
  Shield as ShieldIcon,
  Analytics as AnalyticsIcon,
} from '@mui/icons-material';

const About = () => {
  const technologies = [
    'Python', 'FastAPI', 'React.js', 'PostgreSQL', 'Redis', 'Docker',
    'scikit-learn', 'TensorFlow', 'PyTorch', 'SHAP', 'Material-UI'
  ];

  const features = [
    {
      icon: <PsychologyIcon />,
      title: 'Advanced AI Models',
      description: 'Multi-modal machine learning pipeline analyzing text, images, and behavioral patterns'
    },
    {
      icon: <SpeedIcon />,
      title: 'Real-time Processing',
      description: 'Sub-200ms response times for instant trust score calculations'
    },
    {
      icon: <ShieldIcon />,
      title: 'Fraud Prevention',
      description: 'Proactive anomaly detection using Isolation Forest algorithms'
    },
    {
      icon: <AnalyticsIcon />,
      title: 'Actionable Insights',
      description: 'Comprehensive analytics and recommendations for sellers and platform'
    }
  ];

  return (
    <Container maxWidth="lg" sx={{ py: 4 }}>
      <Box sx={{ textAlign: 'center', mb: 6 }}>
        <Typography variant="h3" sx={{ mb: 3, fontWeight: 700 }}>
          About Bharat Trust Engine
        </Typography>
        <Typography variant="h6" color="text.secondary" sx={{ maxWidth: 800, mx: 'auto' }}>
          An AI-powered trust intelligence platform built for Meesho's hackathon, 
          designed to transform e-commerce uncertainty into customer confidence.
        </Typography>
      </Box>

      <Grid container spacing={4} sx={{ mb: 6 }}>
        {features.map((feature, index) => (
          <Grid item xs={12} md={6} key={index}>
            <Card sx={{ height: '100%' }}>
              <CardContent sx={{ p: 3 }}>
                <Box sx={{ color: 'primary.main', mb: 2 }}>
                  {feature.icon}
                </Box>
                <Typography variant="h6" sx={{ mb: 2, fontWeight: 600 }}>
                  {feature.title}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  {feature.description}
                </Typography>
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>

      <Card sx={{ mb: 6 }}>
        <CardContent sx={{ p: 4 }}>
          <Typography variant="h5" sx={{ mb: 3, fontWeight: 600 }}>
            Technical Architecture
          </Typography>
          <Typography variant="body1" color="text.secondary" sx={{ mb: 3 }}>
            The Bharat Trust Engine implements a three-layer architecture combining advanced machine learning, 
            real-time APIs, and intuitive user interfaces to deliver comprehensive trust intelligence.
          </Typography>
          
          <Typography variant="h6" sx={{ mb: 2, fontWeight: 600 }}>
            Technologies Used:
          </Typography>
          <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1 }}>
            {technologies.map((tech) => (
              <Chip key={tech} label={tech} variant="outlined" />
            ))}
          </Box>
        </CardContent>
      </Card>

      <Card>
        <CardContent sx={{ p: 4 }}>
          <Typography variant="h5" sx={{ mb: 3, fontWeight: 600 }}>
            Hackathon Demo
          </Typography>
          <Typography variant="body1" color="text.secondary">
            This is a demonstration platform built for Meesho's hackathon, showcasing how AI-powered 
            trust intelligence can enhance e-commerce platforms. The system includes real-time trust 
            scoring, fraud detection, seller analytics, and customer-facing trust indicators.
          </Typography>
        </CardContent>
      </Card>
    </Container>
  );
};

export default About;