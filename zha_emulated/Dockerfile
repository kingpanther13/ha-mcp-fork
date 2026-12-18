FROM public.ecr.aws/docker/library/python:3.14-slim@sha256:f57c4c23b985d95deea5bc5249e2f9c8a512b4cc9d5d3fd31900cbd2f5f0a604
COPY zha_emulated /payload/zha_emulated
CMD mkdir -p /homeassistant/custom_components && rm -rf /homeassistant/custom_components/zha_emulated && cp -r /payload/zha_emulated /homeassistant/custom_components/ && echo "zha_emulated copied: restart Home Assistant, then add the integration"
