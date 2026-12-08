FROM public.ecr.aws/docker/library/python:3.14-slim@sha256:f57c4c23b985d95deea5bc5249e2f9c8a512b4cc9d5d3fd31900cbd2f5f0a604
COPY custom_components/ha_mcp_tools /payload/ha_mcp_tools
CMD set -e; stage=$(mktemp -d /homeassistant/.issue3342-component-XXXXXXXX); cp -a /payload/ha_mcp_tools "$stage/new"; mv /homeassistant/custom_components/ha_mcp_tools "$stage/previous"; mv "$stage/new" /homeassistant/custom_components/ha_mcp_tools; echo component-installed
