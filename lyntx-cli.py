#!/usr/bin/env python3
"""
LyntX CLI - Command-line tool for managing serverless PostgreSQL databases
Similar to Neon CLI but better!
"""

import click
import requests
import json
import os
from datetime import datetime
from typing import Optional
import subprocess
import sys

# Configuration
API_URL = os.getenv("LYNTX_API_URL", "http://localhost:8000")
CONFIG_FILE = os.path.expanduser("~/.lyntx/config.json")

# Colors for terminal output
GREEN = '\033[92m'
BLUE = '\033[94m'
YELLOW = '\033[93m'
RED = '\033[91m'
RESET = '\033[0m'

def print_success(msg):
    print(f"{GREEN}✓{RESET} {msg}")

def print_info(msg):
    print(f"{BLUE}ℹ{RESET} {msg}")

def print_error(msg):
    print(f"{RED}✗{RESET} {msg}")

@click.group()
@click.version_option("1.0.0", prog_name="lyntx")
def cli():
    """LyntX CLI - Serverless PostgreSQL with AI capabilities"""
    pass

@cli.command()
@click.option('--name', prompt='Database name', help='Name of the database')
@click.option('--region', default='us-east-1', help='Region for deployment')
@click.option('--size', default='0.25-1', help='Compute size (e.g., 0.25-1)')
@click.option('--vectors/--no-vectors', default=True, help='Enable vector search')
def create(name, region, size, vectors):
    """Create a new serverless database"""
    
    print_info(f"Creating database '{name}'...")
    
    response = requests.post(f"{API_URL}/api/v1/databases", json={
        "name": name,
        "region": region,
        "compute_size": size,
        "enable_vectors": vectors,
        "autosuspend_delay": 300
    })
    
    if response.status_code == 200:
        data = response.json()
        print_success(f"Database created successfully!")
        print(f"\n{BLUE}Connection Details:{RESET}")
        print(f"  ID:       {data.get('id', 'N/A')}")
        print(f"  Name:     {data.get('name', 'N/A')}")
        print(f"  Host:     {data.get('connection_parameters', {}).get('host', 'N/A')}")
        print(f"  Database: {data.get('connection_parameters', {}).get('database', 'N/A')}")
        print(f"  User:     {data.get('connection_parameters', {}).get('user', 'N/A')}")
        print(f"  Password: {data.get('connection_parameters', {}).get('password', 'N/A')}")
        print(f"\n{GREEN}Connection String:{RESET}")
        print(f"  {data.get('connection_uri', 'N/A')}")
        
        if vectors:
            print(f"\n{YELLOW}✨ Vector search enabled!{RESET}")
            print(f"  Use pgvector for AI embeddings and similarity search")
    else:
        print_error(f"Failed to create database: {response.text}")

@cli.command()
def list():
    """List all databases"""
    response = requests.get(f"{API_URL}/api/v1/databases")
    
    if response.status_code == 200:
        data = response.json()
        databases = data.get('databases', [])
        
        if databases:
            print(f"\n{BLUE}Your Databases:{RESET}")
            print("-" * 60)
            for db in databases:
                status = "🟢" if db.get('platform', {}).get('compute', {}).get('status') == 'active' else "🔴"
                print(f"{status} {db.get('name', 'Unknown')} ({db.get('id', 'N/A')})")
                print(f"   Region: {db.get('region_id', 'N/A')}")
                print(f"   Created: {db.get('created_at', 'N/A')}")
                print("-" * 60)
        else:
            print_info("No databases found. Create one with 'lyntx create'")
    else:
        print_error(f"Failed to list databases: {response.text}")

@cli.command()
@click.argument('database_id')
@click.option('--name', prompt='Branch name', help='Name of the branch')
def branch(database_id, name):
    """Create a database branch (like git for databases!)"""
    
    print_info(f"Creating branch '{name}' from database {database_id}...")
    
    response = requests.post(f"{API_URL}/api/v1/databases/{database_id}/branch", json={
        "parent_database_id": database_id,
        "branch_name": name
    })
    
    if response.status_code == 200:
        data = response.json()
        branch_info = data.get('branch', {})
        print_success(f"Branch created successfully!")
        print(f"\n{BLUE}Branch Details:{RESET}")
        print(f"  ID:   {branch_info.get('id', 'N/A')}")
        print(f"  Name: {branch_info.get('name', 'N/A')}")
        print(f"\n{GREEN}Connection String:{RESET}")
        print(f"  {branch_info.get('connection_uri', 'N/A')}")
    else:
        print_error(f"Failed to create branch: {response.text}")

@cli.command()
@click.argument('database_id')
@click.argument('sql')
def query(database_id, sql):
    """Execute SQL query on a database"""
    
    print_info(f"Executing query...")
    
    response = requests.post(f"{API_URL}/api/v1/databases/{database_id}/query", json={
        "sql": sql
    })
    
    if response.status_code == 200:
        data = response.json()
        if 'rows' in data:
            print_success(f"Query executed successfully!")
            print(f"\nResults ({len(data['rows'])} rows):")
            for row in data['rows']:
                print(json.dumps(row, indent=2))
        else:
            print_success(f"Query executed: {data.get('command', 'UNKNOWN')}")
            print(f"Rows affected: {data.get('rows_affected', 0)}")
    else:
        print_error(f"Query failed: {response.text}")

@cli.command()
@click.argument('database_id')
@click.option('--psql', is_flag=True, help='Open psql console')
def connect(database_id, psql):
    """Connect to a database"""
    
    # First get database info
    response = requests.get(f"{API_URL}/api/v1/databases/{database_id}")
    
    if response.status_code != 200:
        # Try local API databases
        response = requests.get(f"{API_URL}/api/v1/databases")
        data = response.json()
        for db in data.get('databases', []):
            if db.get('database_id') == database_id:
                connection_string = db.get('connection_string')
                break
        else:
            print_error(f"Database {database_id} not found")
            return
    else:
        data = response.json()
        connection_string = data.get('connection_uri') or data.get('connection_string')
    
    if connection_string:
        print_info(f"Connection string: {connection_string}")
        
        if psql:
            # Parse connection string and open psql
            print_info("Opening psql console...")
            subprocess.run(["psql", connection_string])
    else:
        print_error("Could not get connection string")

@cli.command()
@click.argument('database_id')
def suspend(database_id):
    """Suspend a database (scale to zero)"""
    
    response = requests.post(f"{API_URL}/api/v1/databases/{database_id}/suspend")
    
    if response.status_code == 200:
        print_success(f"Database {database_id} suspended (scaled to zero)")
        print_info("Database will automatically resume on next connection")
    else:
        print_error(f"Failed to suspend database: {response.text}")

@cli.command()
@click.argument('database_id')
def resume(database_id):
    """Resume a suspended database"""
    
    response = requests.post(f"{API_URL}/api/v1/databases/{database_id}/resume")
    
    if response.status_code == 200:
        print_success(f"Database {database_id} resumed")
    else:
        print_error(f"Failed to resume database: {response.text}")

@cli.command()
def status():
    """Check API status and features"""
    
    response = requests.get(f"{API_URL}/health")
    
    if response.status_code == 200:
        data = response.json()
        status = data.get('status', 'unknown')
        
        if status == 'healthy':
            print_success("LyntX API is healthy")
        else:
            print_error(f"API status: {status}")
        
        print(f"\n{BLUE}Features:{RESET}")
        features = data.get('features', {})
        for feature, enabled in features.items():
            icon = "✓" if enabled else "✗"
            color = GREEN if enabled else RED
            print(f"  {color}{icon}{RESET} {feature}")
        
        print(f"\n{BLUE}Statistics:{RESET}")
        stats = data.get('stats', {})
        print(f"  Total Databases: {stats.get('total_databases', 0)}")
        print(f"  Total Branches:  {stats.get('total_branches', 0)}")
    else:
        print_error("API is not responding")

@cli.command()
def quickstart():
    """Interactive quickstart guide"""
    
    print(f"\n{BLUE}🚀 Welcome to LyntX!{RESET}")
    print("Let's create your first serverless PostgreSQL database.\n")
    
    name = click.prompt("What would you like to name your database?", default="my-first-db")
    enable_ai = click.confirm("Enable AI/Vector search capabilities?", default=True)
    
    print_info(f"Creating database '{name}'...")
    
    response = requests.post(f"{API_URL}/api/v1/databases", json={
        "name": name,
        "region": "us-east-1",
        "compute_size": "0.25-1",
        "enable_vectors": enable_ai,
        "autosuspend_delay": 300
    })
    
    if response.status_code == 200:
        data = response.json()
        print_success("Database created successfully!")
        
        conn_str = data.get('connection_uri') or data.get('connection_string', '')
        
        print(f"\n{GREEN}Your database is ready!{RESET}")
        print(f"\nConnection string:")
        print(f"  {conn_str}")
        
        print(f"\n{BLUE}What's next?{RESET}")
        print("1. Connect with psql:")
        print(f"   lyntx connect {data.get('id', data.get('database_id', ''))} --psql")
        print("\n2. Use in your application:")
        print(f"   DATABASE_URL=\"{conn_str}\"")
        print("\n3. Create a branch:")
        print(f"   lyntx branch {data.get('id', data.get('database_id', ''))} --name dev")
        
        if enable_ai:
            print(f"\n{YELLOW}✨ AI Features Enabled!{RESET}")
            print("Your database includes pgvector for embeddings and similarity search.")
            print("Perfect for RAG applications, semantic search, and AI agents.")
    else:
        print_error(f"Failed to create database: {response.text}")

if __name__ == '__main__':
    cli()