FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends \
    xvfb \
    xauth \
    libxcb-cursor0 \
    libxcb-icccm4 \
    libxcb-image0 \
    libxcb-keysyms1 \
    libxcb-render-util0 \
    libxcb-shape0 \
    libxkbcommon-x11-0 \
    libfontconfig1 \
    && rm -rf /var/lib/apt/lists/*

COPY vendor/ODAFileConverter.deb /tmp/ODAFileConverter.deb
RUN apt-get update && apt-get install -y /tmp/ODAFileConverter.deb \
    && rm /tmp/ODAFileConverter.deb \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt constraints.txt ./
RUN pip install --no-cache-dir -r requirements.txt -c constraints.txt

