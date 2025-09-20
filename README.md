# DuckDB to DataHub Integration

Connect DuckDB databases to DataHub using SQLAlchemy for automated metadata extraction.

## 🚀 Quick Start

### 1. Setup (One Command)
```bash
chmod +x setup_environment.sh && ./setup_environment.sh
```

### 2. Run Test (One Command)
```bash
source venv/bin/activate && python test_duckdb_datahub.py
```

## 📋 What It Does

1. **Creates** a sample DuckDB database with 3 tables (users, products, orders)
2. **Starts** DataHub using `datahub quickstart` (GMS + Frontend)
3. **Extracts** metadata using DataHub's SQLAlchemy connector
4. **Queries** DataHub REST API to retrieve and display metadata

## 🌐 DataHub Access

After running the setup, DataHub will be available at:
- **Frontend**: http://localhost:9002
- **GMS API**: http://localhost:8080

## 🛑 Stop DataHub

When you're done testing:
```bash
datahub docker quickstart --stop
```

## 📁 Files

- **`test_duckdb_datahub.py`** - Main test script
- **`setup_environment.sh`** - Environment setup + DataHub startup
- **`requirements.txt`** - Python dependencies
- **`your_recipe.yaml`** - Template for custom database ingestion
- **`datahub.log`** - DataHub startup logs (auto-generated)

## ⚠️ Compatibility Issues

### ✅ **What Works:**
- **DuckDB 0.9.2** + **duckdb-engine 0.9.2** + **SQLAlchemy 1.4.x** + **DataHub 1.2.0.9**

### ❌ **What Doesn't Work:**
- **DuckDB >=1.2.0** + **duckdb-engine >=0.17.0** + **SQLAlchemy 1.4.x** + **DataHub 1.2.0.9**

### 🔍 **Why Not Compatible:**
DuckDB 1.2.0+ introduced `_duckdb.typing.DuckDBPyType` objects that are not hashable, but SQLAlchemy 1.4.x tries to use them as dictionary keys.

### 💥 **Error You'll See If Using Later Versions:**
```
TypeError: unhashable type: '_duckdb.typing.DuckDBPyType'
```
## 🔧 Requirements

- Python 3.11+
- Docker Desktop (for DataHub)

## 📝 What Gets Created

- **`test_database.duckdb`** - Sample DuckDB database
- **`ingestion_recipe.yaml`** - DataHub configuration
- **`metadata_output.json`** - Extracted metadata (if using file sink)
- **DataHub containers** - Running on ports 8080 and 9002
