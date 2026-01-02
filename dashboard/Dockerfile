# Simple Dockerfile for LyntX Dashboard
FROM node:18-alpine

WORKDIR /app

# Install dependencies
COPY package*.json ./
RUN npm ci --legacy-peer-deps

# Copy application code
COPY . .

# Set environment variables
ENV NODE_ENV=production
ENV NEXT_PUBLIC_API_URL=https://lyntx-api-1076381664461.asia-south1.run.app
ENV NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY=pk_test_YWJsZS1ncmlmZm9uLTIzLmNsZXJrLmFjY291bnRzLmRldiQ

# Build the application
RUN npm run build

# Cloud Run uses PORT environment variable
ENV PORT=8080
EXPOSE 8080

# Start the application
CMD ["npm", "start"]