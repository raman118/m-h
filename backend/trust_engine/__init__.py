"""
Bharat Trust Engine - Core ML Module
====================================

This module implements the multi-modal AI feature vector and trust scoring system
that combines text (TF-IDF), image (CNN), and seller behavior analysis.

Mathematical Foundation:
- Trust Score: S = 100 × (1 - σ(Σ αm*hm(x)))
- TF-IDF: TF-IDF(t,d,D) = tf(t,d) × log(N/df(t))
- Ensemble: Weighted combination of multiple models

Author: Bharat Trust Engine Team
Version: 1.0.0
"""

__version__ = "1.0.0"
__author__ = "Bharat Trust Engine Team"