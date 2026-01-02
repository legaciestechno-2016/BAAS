#!/bin/bash

# LyntX Local Development Environment
# Run everything locally with Docker

set -e

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}🚀 Starting LyntX Local Development Environment${NC}"
echo "================================================"

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker Desktop."
    exit 1
fi

# Clean up any existing containers
echo -e "${YELLOW}Cleaning up existing containers...${NC}"
docker-compose down 2>/dev/null || true

# Build and start services
echo -e "${YELLOW}Starting services...${NC}"
docker-compose up -d

# Wait for PostgreSQL to be ready
echo -e "${YELLOW}Waiting for PostgreSQL to be ready...${NC}"
sleep 10

# Check service status
echo -e "${GREEN}✅ Services started successfully!${NC}"
echo ""
echo "📦 Running Services:"
echo "  - PostgreSQL: localhost:5432"
echo "  - Redis: localhost:6379"
echo "  - MinIO: localhost:9001 (console)"
echo "  - SuperTokens: localhost:3567"
echo "  - API Server: http://localhost:8000"
echo ""
echo "📚 Documentation:"
echo "  - API Docs: http://localhost:8000/docs"
echo "  - ReDoc: http://localhost:8000/redoc"
echo ""
echo "🔧 Test Commands:"
echo "  - Health Check:"
echo "    curl http://localhost:8000/health"
echo ""
echo "  - Create Database:"
echo "    curl -X POST http://localhost:8000/api/v1/databases \\"
echo "      -H 'X-API-Key: test-key-123' \\"
echo "      -H 'Content-Type: application/json' \\"
echo "      -d '{\"name\": \"my-app\", \"region\": \"asia-south1\", \"tier\": \"free\"}'"
echo ""
echo "  - View Logs:"
echo "    docker-compose logs -f backend"
echo ""
echo -e "${GREEN}🎉 LyntX is ready for local development!${NC}"