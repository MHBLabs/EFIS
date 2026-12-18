FROM node:24-bookworm-slim
WORKDIR /app
COPY frontend/package*.json ./
RUN npm ci --no-audit --no-fund && chown -R node:node /app
COPY --chown=node:node frontend/ ./
USER node
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0", "--port", "3000", "--strictPort"]
