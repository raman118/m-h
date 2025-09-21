"""
Image Feature Extraction using CNN
==================================

Implements CNN-based feature extraction for product images using pre-trained models
and custom trust-related visual indicators.
"""

import numpy as np
import pandas as pd
from typing import List, Dict, Any, Optional, Tuple, Union
import cv2
from PIL import Image, ImageStat
import torch
import torch.nn as nn
import torchvision.transforms as transforms
import torchvision.models as models
import logging
from dataclasses import dataclass
from pathlib import Path

logger = logging.getLogger(__name__)


@dataclass
class ImageFeatures:
    """Container for extracted image features."""
    cnn_features: np.ndarray
    quality_score: float
    brightness_score: float
    contrast_score: float
    color_diversity: float
    aspect_ratio: float
    resolution_score: float
    trust_visual_indicators: Dict[str, float]


class ImageFeatureExtractor:
    """
    Advanced image feature extraction using pre-trained CNN and custom visual analysis.
    
    Features extracted:
    - CNN features from pre-trained ResNet
    - Image quality metrics
    - Visual trust indicators
    - Color and composition analysis
    """
    
    def __init__(
        self,
        model_name: str = 'resnet50',
        feature_dim: int = 512,
        input_size: Tuple[int, int] = (224, 224),
        device: str = 'cpu'
    ):
        """
        Initialize the image feature extractor.
        
        Args:
            model_name: Pre-trained model to use ('resnet50', 'resnet18')
            feature_dim: Dimension of extracted features
            input_size: Input image size for the model
            device: Device to run the model on ('cpu' or 'cuda')
        """
        self.model_name = model_name
        self.feature_dim = feature_dim
        self.input_size = input_size
        self.device = device
        
        # Load pre-trained model
        self.model = self._load_pretrained_model()
        self.model.eval()
        
        # Image preprocessing pipeline
        self.transform = transforms.Compose([
            transforms.Resize(input_size),
            transforms.CenterCrop(input_size),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225]
            )
        ])
        
        logger.info(f"Image feature extractor initialized with {model_name}")
    
    def _load_pretrained_model(self) -> nn.Module:
        """Load and modify pre-trained model for feature extraction."""
        if self.model_name == 'resnet50':
            model = models.resnet50(pretrained=True)
            # Remove the final classification layer
            model = nn.Sequential(*list(model.children())[:-1])
        elif self.model_name == 'resnet18':
            model = models.resnet18(pretrained=True)
            model = nn.Sequential(*list(model.children())[:-1])
        else:
            raise ValueError(f"Unsupported model: {self.model_name}")
        
        model.to(self.device)
        return model
    
    def load_image(self, image_path: Union[str, Path]) -> Image.Image:
        """
        Load image from file path.
        
        Args:
            image_path: Path to the image file
            
        Returns:
            PIL Image object
        """
        try:
            image = Image.open(image_path).convert('RGB')
            return image
        except Exception as e:
            logger.error(f"Error loading image {image_path}: {e}")
            # Return a blank image as fallback
            return Image.new('RGB', (224, 224), color='white')
    
    def extract_cnn_features(self, image: Image.Image) -> np.ndarray:
        """
        Extract CNN features from image using pre-trained model.
        
        Args:
            image: PIL Image object
            
        Returns:
            CNN feature vector
        """
        # Preprocess image
        image_tensor = self.transform(image).unsqueeze(0).to(self.device)
        
        # Extract features
        with torch.no_grad():
            features = self.model(image_tensor)
            features = features.view(features.size(0), -1)  # Flatten
            features = features.cpu().numpy()[0]
        
        # Reduce dimensionality if needed
        if len(features) > self.feature_dim:
            # Simple dimensionality reduction by averaging
            step = len(features) // self.feature_dim
            features = features[::step][:self.feature_dim]
        elif len(features) < self.feature_dim:
            # Pad with zeros if needed
            features = np.pad(features, (0, self.feature_dim - len(features)))
        
        return features
    
    def calculate_quality_score(self, image: Image.Image) -> float:
        """
        Calculate image quality score based on various metrics.
        
        Args:
            image: PIL Image object
            
        Returns:
            Quality score (0 to 1)
        """
        # Convert to numpy array
        img_array = np.array(image)
        
        # Calculate sharpness using Laplacian variance
        gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
        laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
        
        # Normalize sharpness score
        sharpness_score = min(laplacian_var / 1000.0, 1.0)
        
        # Calculate noise level (inverse of quality)
        noise_level = np.std(gray) / 255.0
        noise_score = 1.0 - min(noise_level, 1.0)
        
        # Combined quality score
        quality = (sharpness_score + noise_score) / 2.0
        return max(min(quality, 1.0), 0.0)
    
    def calculate_brightness_score(self, image: Image.Image) -> float:
        """
        Calculate image brightness score.
        
        Args:
            image: PIL Image object
            
        Returns:
            Brightness score (0 to 1, 0.5 is optimal)
        """
        # Calculate average brightness
        stat = ImageStat.Stat(image)
        brightness = sum(stat.mean) / (3 * 255.0)  # Normalize to 0-1
        
        # Convert to score where 0.5 is optimal (well-lit)
        if brightness < 0.5:
            return brightness * 2  # Dark images get lower scores
        else:
            return 2 * (1 - brightness)  # Overexposed images get lower scores
    
    def calculate_contrast_score(self, image: Image.Image) -> float:
        """
        Calculate image contrast score.
        
        Args:
            image: PIL Image object
            
        Returns:
            Contrast score (0 to 1)
        """
        # Convert to grayscale for contrast calculation
        gray = image.convert('L')
        img_array = np.array(gray)
        
        # Calculate standard deviation as contrast measure
        contrast = np.std(img_array) / 255.0
        return min(contrast * 2, 1.0)  # Scale appropriately
    
    def calculate_color_diversity(self, image: Image.Image) -> float:
        """
        Calculate color diversity score.
        
        Args:
            image: PIL Image object
            
        Returns:
            Color diversity score (0 to 1)
        """
        # Convert to numpy array
        img_array = np.array(image)
        
        # Calculate number of unique colors (sampled)
        h, w, c = img_array.shape
        pixels = img_array.reshape(-1, c)
        
        # Sample pixels for efficiency
        sample_size = min(10000, len(pixels))
        sampled_pixels = pixels[np.random.choice(len(pixels), sample_size, replace=False)]
        
        # Count unique colors
        unique_colors = len(np.unique(sampled_pixels.view(np.dtype((np.void, sampled_pixels.dtype.itemsize * sampled_pixels.shape[1])))))
        
        # Normalize by maximum possible colors in sample
        diversity = min(unique_colors / sample_size, 1.0)
        return diversity
    
    def calculate_trust_visual_indicators(self, image: Image.Image) -> Dict[str, float]:
        """
        Calculate trust-related visual indicators.
        
        Args:
            image: PIL Image object
            
        Returns:
            Dictionary of trust visual scores
        """
        img_array = np.array(image)
        
        # Professional appearance (based on composition and lighting)
        quality = self.calculate_quality_score(image)
        brightness = self.calculate_brightness_score(image)
        contrast = self.calculate_contrast_score(image)
        
        professional_score = (quality + brightness + contrast) / 3.0
        
        # Background cleanliness (detect if background is clean/white)
        # Simple heuristic: check edges for consistent color
        edges = img_array[0:5, :] + img_array[-5:, :] + img_array[:, 0:5] + img_array[:, -5:]
        edge_std = np.std(edges) / 255.0
        background_cleanliness = 1.0 - min(edge_std * 2, 1.0)
        
        # Image completeness (not cropped/partial)
        aspect_ratio = image.width / image.height
        aspect_score = 1.0 - abs(aspect_ratio - 1.0)  # Closer to square is better
        
        return {
            'professional_appearance': professional_score,
            'background_cleanliness': background_cleanliness,
            'image_completeness': aspect_score,
            'overall_trust_visual': (professional_score + background_cleanliness + aspect_score) / 3.0
        }
    
    def extract_features(self, image_path: Union[str, Path]) -> ImageFeatures:
        """
        Extract all image features from an image file.
        
        Args:
            image_path: Path to the image file
            
        Returns:
            ImageFeatures object containing all extracted features
        """
        # Load image
        image = self.load_image(image_path)
        
        # Extract CNN features
        cnn_features = self.extract_cnn_features(image)
        
        # Calculate quality metrics
        quality_score = self.calculate_quality_score(image)
        brightness_score = self.calculate_brightness_score(image)
        contrast_score = self.calculate_contrast_score(image)
        color_diversity = self.calculate_color_diversity(image)
        
        # Calculate aspect ratio and resolution
        aspect_ratio = image.width / image.height
        resolution_score = min((image.width * image.height) / (1920 * 1080), 1.0)  # Normalize by Full HD
        
        # Calculate trust visual indicators
        trust_indicators = self.calculate_trust_visual_indicators(image)
        
        return ImageFeatures(
            cnn_features=cnn_features,
            quality_score=quality_score,
            brightness_score=brightness_score,
            contrast_score=contrast_score,
            color_diversity=color_diversity,
            aspect_ratio=aspect_ratio,
            resolution_score=resolution_score,
            trust_visual_indicators=trust_indicators
        )
    
    def get_feature_vector(self, image_features: ImageFeatures) -> np.ndarray:
        """
        Convert ImageFeatures to a single feature vector for ML models.
        
        Args:
            image_features: ImageFeatures object
            
        Returns:
            Combined feature vector
        """
        features = []
        
        # CNN features (most important)
        features.extend(image_features.cnn_features)
        
        # Quality metrics
        features.append(image_features.quality_score)
        features.append(image_features.brightness_score)
        features.append(image_features.contrast_score)
        features.append(image_features.color_diversity)
        features.append(image_features.aspect_ratio)
        features.append(image_features.resolution_score)
        
        # Trust visual indicators
        features.extend(image_features.trust_visual_indicators.values())
        
        return np.array(features)


# Mock image data generator for testing without actual images
class MockImageFeatureExtractor(ImageFeatureExtractor):
    """Mock version for testing without actual images or GPU."""
    
    def __init__(self):
        self.feature_dim = 512
        logger.info("Mock image feature extractor initialized")
    
    def extract_features(self, image_path: Union[str, Path]) -> ImageFeatures:
        """Generate mock image features for testing."""
        # Generate random but realistic features
        np.random.seed(hash(str(image_path)) % 2**32)  # Deterministic based on path
        
        cnn_features = np.random.randn(self.feature_dim) * 0.5
        
        return ImageFeatures(
            cnn_features=cnn_features,
            quality_score=np.random.uniform(0.3, 0.9),
            brightness_score=np.random.uniform(0.4, 0.8),
            contrast_score=np.random.uniform(0.3, 0.8),
            color_diversity=np.random.uniform(0.2, 0.7),
            aspect_ratio=np.random.uniform(0.8, 1.5),
            resolution_score=np.random.uniform(0.5, 1.0),
            trust_visual_indicators={
                'professional_appearance': np.random.uniform(0.3, 0.9),
                'background_cleanliness': np.random.uniform(0.2, 0.8),
                'image_completeness': np.random.uniform(0.4, 0.9),
                'overall_trust_visual': np.random.uniform(0.3, 0.8)
            }
        )


# Example usage and testing
if __name__ == "__main__":
    # Test with mock extractor
    mock_extractor = MockImageFeatureExtractor()
    
    # Sample image paths for testing
    sample_images = [
        "product1.jpg",
        "product2.jpg", 
        "product3.jpg"
    ]
    
    # Extract features
    image_features_list = [mock_extractor.extract_features(img) for img in sample_images]
    
    # Convert to feature vectors
    feature_vectors = [mock_extractor.get_feature_vector(img_feat) for img_feat in image_features_list]
    
    print("Image Feature Extraction Test:")
    print(f"Number of features per image: {len(feature_vectors[0])}")
    print(f"Sample quality scores: {[img_feat.quality_score for img_feat in image_features_list]}")
    print(f"Sample feature vector shape: {feature_vectors[0].shape}")