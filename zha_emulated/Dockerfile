FROM public.ecr.aws/docker/library/python:3.14-slim@sha256:22eafb370920ad8b429e0aec3fff433e0669968519f5d60469d83729c138b28b
COPY zha_emulated /payload/zha_emulated
CMD mkdir -p /homeassistant/custom_components && rm -rf /homeassistant/custom_components/zha_emulated && cp -r /payload/zha_emulated /homeassistant/custom_components/ && echo "zha_emulated copied: restart Home Assistant, then add the integration"
