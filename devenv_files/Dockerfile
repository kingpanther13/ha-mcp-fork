FROM public.ecr.aws/docker/library/python:3.13-slim
COPY payload /payload
CMD ["sh", "-c", "mkdir -p /homeassistant/custom_components && cp -r /payload/custom_components/. /homeassistant/custom_components/ && ls -la /homeassistant/custom_components && echo devenv files copied"]
