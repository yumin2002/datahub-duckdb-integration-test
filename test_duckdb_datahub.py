#!/usr/bin/env python3
"""
Simple test script for DuckDB to DataHub integration
This script demonstrates the complete workflow:
1. Creates a sample DuckDB database
2. Ingests metadata into DataHub
3. Retrieves and displays the metadata
"""

import os
import sys
import json
import subprocess
from datetime import datetime
import duckdb

def print_header(title):
    """Print a formatted header"""
    print("\n" + "=" * 60)
    print(f" {title}")
    print("=" * 60)

def print_step(step_num, description):
    """Print a step with formatting"""
    print(f"\n🔧 Step {step_num}: {description}")
    print("-" * 40)

def create_sample_database():
    """Create a sample DuckDB database with test data"""
    print_step(1, "Creating Sample DuckDB Database")
    
    db_path = "test_database.duckdb"
    
    # Remove existing database if it exists
    if os.path.exists(db_path):
        os.remove(db_path)
        print(f"🗑️  Removed existing database: {db_path}")
    
    # Connect to DuckDB
    conn = duckdb.connect(db_path)
    
    try:
        print("📊 Creating tables...")
        
        # Create users table
        conn.execute("""
            CREATE TABLE users (
                user_id INTEGER PRIMARY KEY,
                username VARCHAR(50) NOT NULL,
                email VARCHAR(100) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                is_active BOOLEAN DEFAULT TRUE
            )
        """)
        
        # Create products table
        conn.execute("""
            CREATE TABLE products (
                product_id INTEGER PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                description TEXT,
                price DECIMAL(10,2) NOT NULL,
                category VARCHAR(50),
                stock_quantity INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create orders table
        conn.execute("""
            CREATE TABLE orders (
                order_id INTEGER PRIMARY KEY,
                user_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL,
                total_amount DECIMAL(10,2) NOT NULL,
                order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                status VARCHAR(20) DEFAULT 'pending',
                FOREIGN KEY (user_id) REFERENCES users(user_id),
                FOREIGN KEY (product_id) REFERENCES products(product_id)
            )
        """)
        
        # Insert sample data
        print("📝 Inserting sample data...")
        
        # Users
        conn.executemany("""
            INSERT INTO users (user_id, username, email, created_at, is_active)
            VALUES (?, ?, ?, ?, ?)
        """, [
            (1, 'alice', 'alice@example.com', '2024-01-15 10:30:00', True),
            (2, 'bob', 'bob@example.com', '2024-01-16 14:20:00', True),
            (3, 'charlie', 'charlie@example.com', '2024-01-17 09:15:00', False),
        ])
        
        # Products
        conn.executemany("""
            INSERT INTO products (product_id, name, description, price, category, stock_quantity, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, [
            (1, 'Laptop', 'High-performance laptop', 999.99, 'Electronics', 10, '2024-01-10 08:00:00'),
            (2, 'Mouse', 'Wireless mouse', 29.99, 'Electronics', 50, '2024-01-11 09:30:00'),
            (3, 'Keyboard', 'Mechanical keyboard', 79.99, 'Electronics', 25, '2024-01-12 10:15:00'),
        ])
        
        # Orders
        conn.executemany("""
            INSERT INTO orders (order_id, user_id, product_id, quantity, total_amount, order_date, status)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, [
            (1, 1, 1, 1, 999.99, '2024-01-20 10:30:00', 'completed'),
            (2, 1, 2, 2, 59.98, '2024-01-20 10:35:00', 'completed'),
            (3, 2, 3, 1, 79.99, '2024-01-21 14:20:00', 'shipped'),
        ])
        
        print(f"✅ Database created successfully: {db_path}")
        
        # Show sample data
        print("\n📋 Sample data preview:")
        print("\nUsers:")
        for row in conn.execute("SELECT * FROM users").fetchall():
            print(f"  {row}")
        
        print("\nProducts:")
        for row in conn.execute("SELECT * FROM products").fetchall():
            print(f"  {row}")
        
        print("\nOrders:")
        for row in conn.execute("SELECT * FROM orders").fetchall():
            print(f"  {row}")
        
        return db_path
        
    finally:
        conn.close()

def create_ingestion_recipe(db_path):
    """Create DataHub ingestion recipe"""
    print_step(2, "Creating DataHub Ingestion Recipe")
    
    recipe_content = f"""source:
  type: sqlalchemy
  config:
    connect_uri: "duckdb:///{os.path.abspath(db_path)}"
    platform: duckdb

sink:
  type: file
  config:
    filename: "metadata_output.json"
"""
    
    with open("ingestion_recipe.yaml", "w") as f:
        f.write(recipe_content)
    
    print("✅ Ingestion recipe created: ingestion_recipe.yaml")
    print("   (configured to write metadata to file)")
    return "ingestion_recipe.yaml"

def run_datahub_ingestion(recipe_file):
    """Run DataHub ingestion"""
    print_step(3, "Running DataHub Ingestion")
    
    try:
        # Check if DataHub is available
        result = subprocess.run(
            ["datahub", "--version"], 
            capture_output=True, 
            text=True, 
            check=True
        )
        print(f"✅ DataHub version: {result.stdout.strip()}")
        
        # Run ingestion
        print("🔄 Running ingestion...")
        result = subprocess.run(
            ["datahub", "ingest", "-c", recipe_file],
            capture_output=True,
            text=True,
            check=True
        )
        
        print("✅ Ingestion completed successfully!")
        print("\nIngestion output:")
        print(result.stdout)
        
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Ingestion failed: {e}")
        if e.stderr:
            print(f"Error details: {e.stderr}")
        return False
    except FileNotFoundError:
        print("❌ DataHub not found. Please install it first:")
        print("  pip install acryl-datahub[sqlalchemy]")
        return False

def display_metadata():
    """Display the extracted metadata"""
    print_step(4, "Displaying Extracted Metadata")
    
    metadata_file = "metadata_output.json"
    
    if not os.path.exists(metadata_file):
        print(f"❌ Metadata file not found: {metadata_file}")
        return
    
    try:
        with open(metadata_file, 'r') as f:
            metadata = json.load(f)
        
        print(f"📊 Total datasets extracted: {len(metadata)}")
        print()
        
        for i, record in enumerate(metadata, 1):
            print(f"📋 Dataset {i}:")
            print("-" * 30)
            
            if 'proposedSnapshot' in record:
                snapshot_data = record['proposedSnapshot']
                
                if 'com.linkedin.pegasus2avro.metadata.snapshot.DatasetSnapshot' in snapshot_data:
                    dataset_snapshot = snapshot_data['com.linkedin.pegasus2avro.metadata.snapshot.DatasetSnapshot']
                    
                    # Extract URN and dataset name
                    urn = dataset_snapshot.get('urn', 'N/A')
                    print(f"🔗 URN: {urn}")
                    
                    if 'urn:li:dataset:' in urn:
                        dataset_name = urn.split(',')[-2] if ',' in urn else 'N/A'
                        print(f"📝 Dataset: {dataset_name}")
                    
                    # Process schema aspects
                    if 'aspects' in dataset_snapshot:
                        for aspect in dataset_snapshot['aspects']:
                            if 'com.linkedin.pegasus2avro.schema.SchemaMetadata' in aspect:
                                schema = aspect['com.linkedin.pegasus2avro.schema.SchemaMetadata']
                                print(f"🗂️  Schema: {schema.get('schemaName', 'N/A')}")
                                print(f"🏷️  Platform: {schema.get('platform', 'N/A')}")
                                
                                # Display fields
                                if 'fields' in schema:
                                    print(f"📋 Fields ({len(schema['fields'])}):")
                                    for field in schema['fields']:
                                        field_name = field.get('fieldPath', 'N/A')
                                        field_type = field.get('nativeDataType', 'N/A')
                                        nullable = field.get('nullable', False)
                                        nullable_str = " (nullable)" if nullable else " (not null)"
                                        print(f"   • {field_name}: {field_type}{nullable_str}")
                    print()
        
        print("✅ Metadata display completed!")
        
    except json.JSONDecodeError as e:
        print(f"❌ Error parsing JSON: {e}")
    except Exception as e:
        print(f"❌ Error reading metadata: {e}")

def cleanup_files():
    """Clean up temporary files"""
    print_step(5, "Cleanup")
    
    files_to_remove = [
        "test_database.duckdb",
        "ingestion_recipe.yaml",
        "metadata_output.json"
    ]
    
    for file in files_to_remove:
        if os.path.exists(file):
            os.remove(file)
            print(f"🗑️  Removed: {file}")
    
    print("✅ Cleanup completed!")

def main():
    """Main test function"""
    print_header("DuckDB to DataHub Integration Test")
    print(f"🕐 Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    try:
        # Step 1: Create database
        db_path = create_sample_database()
        
        # Step 2: Create recipe
        recipe_file = create_ingestion_recipe(db_path)
        
        # Step 3: Run ingestion
        if run_datahub_ingestion(recipe_file):
            # Step 4: Display metadata
            display_metadata()
        
        # Ask about cleanup
        cleanup_choice = input("\n🧹 Would you like to clean up temporary files? (y/n): ").lower()
        if cleanup_choice in ['y', 'yes']:
            cleanup_files()
        else:
            print("📁 Files preserved for inspection:")
            print("  - test_database.duckdb (DuckDB database)")
            print("  - ingestion_recipe.yaml (DataHub recipe)")
            print("  - metadata_output.json (extracted metadata)")
        
        print_header("Test Completed Successfully! 🎉")
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Test interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()