FROM ubuntu:22.04

# Install dependencies
RUN apt-get update && apt-get install -y \
    git \
    python3 \
    python3-pip \
    python2 \
    curl \
    gnuplot \
    make \
    perl \
    && rm -rf /var/lib/apt/lists/*

# Create directory structures
RUN mkdir /app /usr/local/share/gitstats

# Clone gitstats repository
RUN git clone https://github.com/hoxu/gitstats.git /opt/gitstats

# Build and install gitstats
WORKDIR /opt/gitstats
RUN make install

# Copy flask application
COPY app.py requirements.txt /app

# Set the working directory
WORKDIR /app

# Install python dependencies
RUN pip install -r requirements.txt

# Expose application on port 8080
EXPOSE 8080

# Run application
ENTRYPOINT [ "/usr/bin/python3" ]
CMD [ "app.py" ]
