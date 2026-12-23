FROM public.ecr.aws/docker/library/python:3.14-slim@sha256:f184ac0582d6fbb935f7398493e0e2dc0a378afb0ee0ce9fe9cf42529e419f76
COPY zha_emulated /payload/zha_emulated
CMD mkdir -p /homeassistant/custom_components && rm -rf /homeassistant/custom_components/zha_emulated && cp -r /payload/zha_emulated /homeassistant/custom_components/ && echo "zha_emulated copied: restart Home Assistant, then add the integration"
