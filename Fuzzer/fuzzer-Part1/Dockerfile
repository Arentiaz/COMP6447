# Start from a default ubuntu image.
FROM ubuntu:22.04

# Install basic dependencies
RUN apt-get update && apt-get install -y binutils \
    build-essential \
    python3 \
    python3-pip \
    grep \
    && rm -rf /var/lib/apt/lists/*
    

COPY fuzzer.py /fuzzer.py

# Run the fuzzer
CMD ["python3", "/fuzzer.py"]
