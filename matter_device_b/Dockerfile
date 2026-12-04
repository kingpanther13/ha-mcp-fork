FROM public.ecr.aws/docker/library/node:22.23.5-slim
WORKDIR /srv/matter
COPY package.json package-lock.json device.mjs ./
RUN npm ci --no-audit --no-fund
CMD ["node", "device.mjs"]
