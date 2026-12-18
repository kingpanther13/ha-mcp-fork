FROM public.ecr.aws/docker/library/python:3.14-slim@sha256:f57c4c23b985d95deea5bc5249e2f9c8a512b4cc9d5d3fd31900cbd2f5f0a604
WORKDIR /srv/app
COPY otbr_fake.py ./
CMD ["python3", "-u", "otbr_fake.py"]
