FROM public.ecr.aws/docker/library/node:22.23.5-slim
WORKDIR /srv/zwave
COPY package.json package-lock.json server.mjs ./
RUN npm ci --no-audit --no-fund
CMD ["node", "server.mjs"]
