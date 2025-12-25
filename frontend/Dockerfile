# ==========================================================================
# MULTI-STAGE DOCKERFILE - FRONTEND OPTIMIZED FOR FAST BUILDS
# ==========================================================================

# ========== STAGE 1: DEPENDENCIES (CACHED LAYER) ==========
FROM node:18-alpine AS deps

# Set working directory
WORKDIR /app

# Copy package files for better Docker layer caching
# This layer only rebuilds when dependencies change
COPY package*.json ./

# Install dependencies with npm ci for faster, reliable builds
RUN npm ci --only=production --silent

# ========== STAGE 2: BUILD (DEVELOPMENT DEPS) ==========
FROM node:18-alpine AS builder

WORKDIR /app

# Copy package files
COPY package*.json ./

    # Install all dependencies (including dev deps for build)
    RUN npm install --silent --no-fund --no-audit

    # Copy source code
    COPY . .

    # Build application with optimizations
    RUN npm run build

# ========== STAGE 3: PRODUCTION (NGINX SERVE) ==========
FROM nginx:1.25-alpine AS production

# Install curl for health checks
RUN apk add --no-cache curl

# Copy built application from builder stage
COPY --from=builder /app/dist /usr/share/nginx/html

# Create nginx user and set permissions
RUN chown -R nginx:nginx /usr/share/nginx/html && \
    chmod -R 755 /usr/share/nginx/html

# Don't switch to non-root user for nginx - it needs root privileges
# USER nginx

# Expose port 80
EXPOSE 80

# Health check
HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
    CMD curl -f http://localhost/ || exit 1

# Start nginx
CMD ["nginx", "-g", "daemon off;"]
