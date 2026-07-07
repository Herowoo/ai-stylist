# ── Build stage ──
FROM node:20-alpine AS builder

WORKDIR /app
COPY package.json .
RUN npm ci --only=production

COPY . .
RUN npm run build

# ── Production stage ──
FROM node:20-alpine

WORKDIR /app

# Copy built assets and production deps only
COPY --from=builder /app/.next .next
COPY --from=builder /app/node_modules node_modules
COPY --from=builder /app/public public
COPY --from=builder /app/package.json .
COPY --from=builder /app/next.config.js .

# Create non-root user
RUN addgroup --system app && adduser --system --ingroup app app
RUN chown -R app:app /app
USER app

EXPOSE 3000

ENV NODE_ENV=production
CMD ["npm", "start"]
