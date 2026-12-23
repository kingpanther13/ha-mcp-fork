FROM public.ecr.aws/docker/library/python:3.14-slim@sha256:f184ac0582d6fbb935f7398493e0e2dc0a378afb0ee0ce9fe9cf42529e419f76
WORKDIR /srv/app
COPY otbr_fake.py ./
CMD ["python3", "-u", "otbr_fake.py"]
