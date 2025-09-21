import React from 'react';
import {
  Box,
  Container,
  Typography,
  Grid,
  Card,
  CardContent,
  LinearProgress,
  Chip,
} from '@mui/material';
import {
  TrendingUp as TrendingUpIcon,
  Security as SecurityIcon,
  Warning as WarningIcon,
  CheckCircle as CheckCircleIcon,
} from '@mui/icons-material';

const TrustDashboard = () => {
  const metrics = [
    {
      title: 'Platform Trust Score',
      value: 84,
      change: '+3.2%',
      icon: <SecurityIcon />,
      color: 'success.main',
    },
    {
      title: 'Fraud Detection Rate',
      value: 92,
      change: '+1.8%',
      icon: <CheckCircleIcon />,
      color: 'primary.main',
    },
    {
      title: 'Active Alerts',
      value: 23,
      change: '-12%',
      icon: <WarningIcon />,
      color: 'warning.main',
    },
    {
      title: 'Processing Speed',
      value: 95,
      change: '+0.5%',
      icon: <TrendingUpIcon />,
      color: 'info.main',
    },
  ];

  return (
    <Container maxWidth="lg" sx={{ py: 4 }}>
      <Box sx={{ mb: 4 }}>
        <Typography variant="h3" sx={{ mb: 2, fontWeight: 700 }}>
          Trust Intelligence Dashboard
        </Typography>
        <Typography variant="h6" color="text.secondary">
          Real-time insights into platform trust metrics and AI performance
        </Typography>
      </Box>

      <Grid container spacing={4}>
        {metrics.map((metric, index) => (
          <Grid item xs={12} sm={6} md={3} key={index}>
            <Card>
              <CardContent sx={{ textAlign: 'center', p: 3 }}>
                <Box sx={{ color: metric.color, mb: 2 }}>
                  {metric.icon}
                </Box>
                <Typography variant="h4" sx={{ fontWeight: 700, mb: 1 }}>
                  {metric.value}
                  {index < 2 && '%'}
                </Typography>
                <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                  {metric.title}
                </Typography>
                <Chip
                  label={metric.change}
                  size="small"
                  color={metric.change.startsWith('+') ? 'success' : 'error'}
                />
                <LinearProgress
                  variant="determinate"
                  value={metric.value}
                  sx={{
                    mt: 2,
                    height: 6,
                    borderRadius: 3,
                    backgroundColor: 'grey.200',
                    '& .MuiLinearProgress-bar': {
                      backgroundColor: metric.color,
                      borderRadius: 3,
                    },
                  }}
                />
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>

      <Box sx={{ mt: 6 }}>
        <Typography variant="h5" sx={{ mb: 3, fontWeight: 600 }}>
          AI Model Performance
        </Typography>
        <Card>
          <CardContent sx={{ p: 3 }}>
            <Typography variant="body1" color="text.secondary">
              Detailed analytics and performance metrics would be displayed here, including:
            </Typography>
            <Box component="ul" sx={{ mt: 2, pl: 2 }}>
              <li>Trust score accuracy over time</li>
              <li>Fraud detection precision and recall</li>
              <li>Processing latency metrics</li>
              <li>Model confidence distributions</li>
              <li>Alert resolution rates</li>
            </Box>
          </CardContent>
        </Card>
      </Box>
    </Container>
  );
};

export default TrustDashboard;