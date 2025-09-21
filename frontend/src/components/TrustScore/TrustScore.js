import React from 'react';
import { Box, Typography, Chip, LinearProgress, Tooltip, useTheme } from '@mui/material';
import {
  Verified as VerifiedIcon,
  Warning as WarningIcon,
  Error as ErrorIcon,
  Shield as ShieldIcon,
} from '@mui/icons-material';

const TrustScore = ({ 
  score, 
  size = 'medium', 
  showDetails = false, 
  showIcon = true,
  showLabel = true,
  confidence = null,
  riskLevel = null 
}) => {
  const theme = useTheme();

  // Determine trust level and colors
  const getTrustLevel = (score) => {
    if (score >= 80) return 'high';
    if (score >= 60) return 'medium';
    return 'low';
  };

  const getTrustColor = (score) => {
    if (score >= 80) return theme.palette.success.main;
    if (score >= 60) return theme.palette.warning.main;
    return theme.palette.error.main;
  };

  const getTrustIcon = (score) => {
    if (score >= 80) return <VerifiedIcon />;
    if (score >= 60) return <WarningIcon />;
    return <ErrorIcon />;
  };

  const getTrustLabel = (score) => {
    if (score >= 80) return 'High Trust';
    if (score >= 60) return 'Medium Trust';
    return 'Low Trust';
  };

  const trustLevel = getTrustLevel(score);
  const trustColor = getTrustColor(score);
  const trustIcon = getTrustIcon(score);
  const trustLabel = getTrustLabel(score);

  // Size configurations
  const sizeConfig = {
    small: {
      fontSize: '0.875rem',
      iconSize: 16,
      height: 32,
      padding: '4px 8px',
    },
    medium: {
      fontSize: '1rem',
      iconSize: 20,
      height: 40,
      padding: '8px 12px',
    },
    large: {
      fontSize: '1.25rem',
      iconSize: 24,
      height: 48,
      padding: '12px 16px',
    },
  };

  const config = sizeConfig[size];

  if (showDetails) {
    return (
      <Box sx={{ p: 2, backgroundColor: 'background.paper', borderRadius: 2 }}>
        {/* Main Trust Score */}
        <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
          <Box sx={{ flex: 1 }}>
            <Typography variant="h4" sx={{ color: trustColor, fontWeight: 700 }}>
              {score}
              <Typography component="span" variant="h6" sx={{ color: 'text.secondary', ml: 0.5 }}>
                /100
              </Typography>
            </Typography>
            <Typography variant="body2" sx={{ color: 'text.secondary' }}>
              Trust Score
            </Typography>
          </Box>
          
          <Box sx={{ textAlign: 'center' }}>
            <Box
              sx={{
                color: trustColor,
                fontSize: 48,
                display: 'flex',
                justifyContent: 'center',
                mb: 1,
              }}
            >
              <ShieldIcon sx={{ fontSize: 'inherit' }} />
            </Box>
            <Chip
              label={trustLabel}
              sx={{
                backgroundColor: trustColor,
                color: 'white',
                fontWeight: 600,
              }}
            />
          </Box>
        </Box>

        {/* Progress Bar */}
        <Box sx={{ mb: 2 }}>
          <LinearProgress
            variant="determinate"
            value={score}
            sx={{
              height: 8,
              borderRadius: 4,
              backgroundColor: theme.palette.grey[200],
              '& .MuiLinearProgress-bar': {
                backgroundColor: trustColor,
                borderRadius: 4,
              },
            }}
          />
        </Box>

        {/* Additional Metrics */}
        {(confidence || riskLevel) && (
          <Box sx={{ display: 'flex', gap: 2, flexWrap: 'wrap' }}>
            {confidence && (
              <Box>
                <Typography variant="caption" sx={{ color: 'text.secondary' }}>
                  Confidence
                </Typography>
                <Typography variant="body2" sx={{ fontWeight: 600 }}>
                  {Math.round(confidence * 100)}%
                </Typography>
              </Box>
            )}
            {riskLevel && (
              <Box>
                <Typography variant="caption" sx={{ color: 'text.secondary' }}>
                  Risk Level
                </Typography>
                <Typography variant="body2" sx={{ fontWeight: 600, textTransform: 'capitalize' }}>
                  {riskLevel}
                </Typography>
              </Box>
            )}
          </Box>
        )}
      </Box>
    );
  }

  // Compact display
  return (
    <Tooltip title={`Trust Score: ${score}/100 (${trustLabel})`} arrow>
      <Chip
        icon={showIcon ? trustIcon : undefined}
        label={
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5 }}>
            <Typography
              variant="body2"
              sx={{
                fontWeight: 700,
                fontSize: config.fontSize,
              }}
            >
              {score}
            </Typography>
            {showLabel && (
              <Typography
                variant="caption"
                sx={{
                  fontSize: '0.75rem',
                  opacity: 0.9,
                }}
              >
                Trust
              </Typography>
            )}
          </Box>
        }
        sx={{
          backgroundColor: trustColor,
          color: 'white',
          fontWeight: 600,
          height: config.height,
          px: config.padding,
          '& .MuiChip-icon': {
            fontSize: config.iconSize,
            color: 'white',
          },
          '&:hover': {
            backgroundColor: trustColor,
            opacity: 0.9,
          },
        }}
      />
    </Tooltip>
  );
};

export default TrustScore;