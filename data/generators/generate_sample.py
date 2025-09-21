"""
Generate Sample Dataset
=======================

Run this script to generate a smaller sample dataset for testing and development.
"""

import sys
import os

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from master_pipeline import MasterDataPipeline, DataGenerationConfig

def main():
    """Generate a smaller sample dataset for testing."""
    print("🚀 Generating Sample Dataset for Bharat Trust Engine")
    print("=" * 60)
    
    # Smaller config for quick testing
    config = DataGenerationConfig(
        num_sellers=50,
        num_products=500,
        num_customers=200,
        num_orders=1000
    )
    
    print(f"Configuration:")
    print(f"  • Sellers: {config.num_sellers}")
    print(f"  • Products: {config.num_products}")
    print(f"  • Customers: {config.num_customers}")
    print(f"  • Orders: {config.num_orders}")
    print()
    
    # Generate dataset
    pipeline = MasterDataPipeline(config)
    file_paths = pipeline.generate_complete_dataset()
    
    print("\n✅ Sample dataset generation completed!")
    print("Files generated:")
    for name, path in file_paths.items():
        print(f"  • {name}: {path}")

if __name__ == "__main__":
    main()