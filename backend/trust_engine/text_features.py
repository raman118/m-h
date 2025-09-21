"""
Text Feature Extraction using TF-IDF
=====================================

Implements TF-IDF feature extraction for product descriptions and reviews
with mathematical formulation: TF-IDF(t,d,D) = tf(t,d) × log(N/df(t))
"""

import numpy as np
import pandas as pd
from typing import List, Dict, Any, Optional, Tuple
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import PorterStemmer
import re
import logging
from dataclasses import dataclass

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

logger = logging.getLogger(__name__)


@dataclass
class TextFeatures:
    """Container for extracted text features."""
    tfidf_features: np.ndarray
    feature_names: List[str]
    trust_keywords_score: float
    sentiment_indicators: Dict[str, float]
    readability_score: float
    length_features: Dict[str, int]


class TextFeatureExtractor:
    """
    Advanced text feature extraction using TF-IDF and custom trust indicators.
    
    Features extracted:
    - TF-IDF vectors with dimensionality reduction
    - Trust-specific keyword scoring
    - Sentiment indicators
    - Text quality metrics
    - Length-based features
    """
    
    def __init__(
        self,
        max_features: int = 5000,
        svd_components: int = 100,
        min_df: int = 2,
        max_df: float = 0.95,
        ngram_range: Tuple[int, int] = (1, 2)
    ):
        """
        Initialize the text feature extractor.
        
        Args:
            max_features: Maximum number of TF-IDF features
            svd_components: Number of SVD components for dimensionality reduction
            min_df: Minimum document frequency for TF-IDF
            max_df: Maximum document frequency for TF-IDF
            ngram_range: N-gram range for TF-IDF
        """
        self.max_features = max_features
        self.svd_components = svd_components
        self.min_df = min_df
        self.max_df = max_df
        self.ngram_range = ngram_range
        
        # Initialize components
        self.tfidf_vectorizer = TfidfVectorizer(
            max_features=max_features,
            min_df=min_df,
            max_df=max_df,
            ngram_range=ngram_range,
            stop_words='english',
            lowercase=True,
            strip_accents='ascii'
        )
        
        self.svd = TruncatedSVD(n_components=svd_components, random_state=42)
        self.stemmer = PorterStemmer()
        self.stop_words = set(stopwords.words('english'))
        
        # Trust-specific keywords (positive and negative)
        self.trust_keywords = {
            'positive': [
                'genuine', 'authentic', 'original', 'quality', 'excellent',
                'trusted', 'verified', 'premium', 'branded', 'warranty',
                'guarantee', 'certified', 'reliable', 'durable', 'satisfaction',
                'recommended', 'fast delivery', 'secure payment', 'return policy'
            ],
            'negative': [
                'fake', 'duplicate', 'copy', 'cheap', 'poor quality',
                'defective', 'damaged', 'fraud', 'scam', 'suspicious',
                'delay', 'cancelled', 'refund issue', 'complaint',
                'poor service', 'not delivered', 'wrong product'
            ]
        }
        
        self.is_fitted = False
    
    def preprocess_text(self, text: str) -> str:
        """
        Preprocess text for feature extraction.
        
        Args:
            text: Raw text to preprocess
            
        Returns:
            Preprocessed and cleaned text
        """
        if not isinstance(text, str):
            return ""
        
        # Convert to lowercase
        text = text.lower()
        
        # Remove special characters and digits
        text = re.sub(r'[^a-zA-Z\s]', ' ', text)
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        # Tokenize and remove stopwords
        tokens = word_tokenize(text)
        tokens = [self.stemmer.stem(token) for token in tokens 
                 if token not in self.stop_words and len(token) > 2]
        
        return ' '.join(tokens)
    
    def calculate_trust_keywords_score(self, text: str) -> float:
        """
        Calculate trust keywords score based on positive/negative indicators.
        
        Args:
            text: Text to analyze
            
        Returns:
            Trust keywords score (-1 to 1)
        """
        text_lower = text.lower()
        
        positive_count = sum(1 for keyword in self.trust_keywords['positive'] 
                           if keyword in text_lower)
        negative_count = sum(1 for keyword in self.trust_keywords['negative'] 
                           if keyword in text_lower)
        
        total_count = positive_count + negative_count
        if total_count == 0:
            return 0.0
        
        return (positive_count - negative_count) / total_count
    
    def calculate_sentiment_indicators(self, text: str) -> Dict[str, float]:
        """
        Calculate basic sentiment indicators.
        
        Args:
            text: Text to analyze
            
        Returns:
            Dictionary of sentiment scores
        """
        # Simple sentiment indicators based on word patterns
        words = text.lower().split()
        total_words = len(words)
        
        if total_words == 0:
            return {'positive_ratio': 0.0, 'negative_ratio': 0.0, 'neutral_ratio': 1.0}
        
        positive_words = ['good', 'great', 'excellent', 'amazing', 'perfect', 
                         'love', 'like', 'recommend', 'happy', 'satisfied']
        negative_words = ['bad', 'poor', 'terrible', 'awful', 'worst', 
                         'hate', 'dislike', 'disappointed', 'unsatisfied']
        
        positive_count = sum(1 for word in words if word in positive_words)
        negative_count = sum(1 for word in words if word in negative_words)
        neutral_count = total_words - positive_count - negative_count
        
        return {
            'positive_ratio': positive_count / total_words,
            'negative_ratio': negative_count / total_words,
            'neutral_ratio': neutral_count / total_words
        }
    
    def calculate_readability_score(self, text: str) -> float:
        """
        Calculate simple readability score based on sentence and word length.
        
        Args:
            text: Text to analyze
            
        Returns:
            Readability score (0 to 1, higher is more readable)
        """
        sentences = text.split('.')
        words = text.split()
        
        if len(sentences) == 0 or len(words) == 0:
            return 0.0
        
        avg_sentence_length = len(words) / len(sentences)
        avg_word_length = sum(len(word) for word in words) / len(words)
        
        # Simple readability score (normalized)
        readability = 1.0 / (1.0 + 0.1 * avg_sentence_length + 0.05 * avg_word_length)
        return min(max(readability, 0.0), 1.0)
    
    def calculate_length_features(self, text: str) -> Dict[str, int]:
        """
        Calculate various length-based features.
        
        Args:
            text: Text to analyze
            
        Returns:
            Dictionary of length features
        """
        return {
            'char_count': len(text),
            'word_count': len(text.split()),
            'sentence_count': len(text.split('.')),
            'avg_word_length': int(np.mean([len(word) for word in text.split()]) if text.split() else 0)
        }
    
    def fit(self, texts: List[str]) -> 'TextFeatureExtractor':
        """
        Fit the text feature extractor on training data.
        
        Args:
            texts: List of texts to fit on
            
        Returns:
            Self (fitted extractor)
        """
        logger.info(f"Fitting text feature extractor on {len(texts)} documents")
        
        # Preprocess texts
        preprocessed_texts = [self.preprocess_text(text) for text in texts]
        
        # Fit TF-IDF vectorizer
        tfidf_matrix = self.tfidf_vectorizer.fit_transform(preprocessed_texts)
        
        # Fit SVD for dimensionality reduction
        self.svd.fit(tfidf_matrix)
        
        self.is_fitted = True
        logger.info("Text feature extractor fitted successfully")
        
        return self
    
    def transform(self, texts: List[str]) -> List[TextFeatures]:
        """
        Transform texts into feature vectors.
        
        Args:
            texts: List of texts to transform
            
        Returns:
            List of TextFeatures objects
        """
        if not self.is_fitted:
            raise ValueError("TextFeatureExtractor must be fitted before transform")
        
        logger.info(f"Transforming {len(texts)} documents")
        
        features_list = []
        
        for text in texts:
            # Preprocess text
            preprocessed_text = self.preprocess_text(text)
            
            # TF-IDF features
            tfidf_vector = self.tfidf_vectorizer.transform([preprocessed_text])
            tfidf_reduced = self.svd.transform(tfidf_vector)[0]
            
            # Trust keywords score
            trust_score = self.calculate_trust_keywords_score(text)
            
            # Sentiment indicators
            sentiment = self.calculate_sentiment_indicators(text)
            
            # Readability score
            readability = self.calculate_readability_score(text)
            
            # Length features
            length_features = self.calculate_length_features(text)
            
            features = TextFeatures(
                tfidf_features=tfidf_reduced,
                feature_names=[f"tfidf_{i}" for i in range(len(tfidf_reduced))],
                trust_keywords_score=trust_score,
                sentiment_indicators=sentiment,
                readability_score=readability,
                length_features=length_features
            )
            
            features_list.append(features)
        
        logger.info("Text transformation completed")
        return features_list
    
    def fit_transform(self, texts: List[str]) -> List[TextFeatures]:
        """
        Fit the extractor and transform texts in one step.
        
        Args:
            texts: List of texts to fit and transform
            
        Returns:
            List of TextFeatures objects
        """
        return self.fit(texts).transform(texts)
    
    def get_feature_vector(self, text_features: TextFeatures) -> np.ndarray:
        """
        Convert TextFeatures to a single feature vector for ML models.
        
        Args:
            text_features: TextFeatures object
            
        Returns:
            Combined feature vector
        """
        features = []
        
        # TF-IDF features
        features.extend(text_features.tfidf_features)
        
        # Trust keywords score
        features.append(text_features.trust_keywords_score)
        
        # Sentiment features
        features.extend(text_features.sentiment_indicators.values())
        
        # Readability score
        features.append(text_features.readability_score)
        
        # Length features (normalized)
        features.append(np.log1p(text_features.length_features['char_count']))
        features.append(np.log1p(text_features.length_features['word_count']))
        features.append(np.log1p(text_features.length_features['sentence_count']))
        features.append(text_features.length_features['avg_word_length'])
        
        return np.array(features)


# Example usage and testing
if __name__ == "__main__":
    # Sample product descriptions for testing
    sample_texts = [
        "Authentic branded smartphone with excellent quality and fast delivery. Genuine product with warranty.",
        "Poor quality duplicate phone. Fake product with cheap materials. Not recommended.",
        "Good phone with decent features. Average quality but value for money.",
        "Premium original device with certified quality. Trusted brand with guarantee."
    ]
    
    # Initialize and test the extractor
    extractor = TextFeatureExtractor()
    text_features_list = extractor.fit_transform(sample_texts)
    
    # Convert to feature vectors
    feature_vectors = [extractor.get_feature_vector(tf) for tf in text_features_list]
    
    print("Text Feature Extraction Test:")
    print(f"Number of features per text: {len(feature_vectors[0])}")
    print(f"Sample trust scores: {[tf.trust_keywords_score for tf in text_features_list]}")
    print(f"Sample feature vector shape: {feature_vectors[0].shape}")