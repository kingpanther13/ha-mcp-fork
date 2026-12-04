FROM public.ecr.aws/docker/library/python:3.14-slim@sha256:22eafb370920ad8b429e0aec3fff433e0669968519f5d60469d83729c138b28b
WORKDIR /srv/otbr
COPY otbr_fake.py ./
CMD ["python3", "-u", "otbr_fake.py"]
