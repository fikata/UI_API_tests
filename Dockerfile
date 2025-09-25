# syntax=docker/dockerfile:1
# Lightweight Python base image
FROM python:3.12-slim

# Set noninteractive frontend for apt
ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

# Install system dependencies and Google Chrome
# - curl, gnupg: for adding Google signing key
# - fonts-liberation: common fonts to avoid rendering issues
# - Google Chrome Stable for Selenium tests (mobile emulation is Chrome-only)
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        ca-certificates \
        curl \
        gnupg \
        unzip \
        fonts-liberation \
        libgtk-3-0 \
        libnss3 \
        libasound2 \
        libx11-6 \
        libxkbcommon0 \
        libx11-xcb1 \
        libxcomposite1 \
        libxcursor1 \
        libxdamage1 \
        libxrandr2 \
        libgbm1 \
        libdrm2 \
        libxshmfence1 \
        xdg-utils \
    && mkdir -p /etc/apt/keyrings \
    && curl -fsSL https://dl.google.com/linux/linux_signing_key.pub | gpg --dearmor -o /etc/apt/keyrings/google.gpg \
    && echo "deb [arch=amd64 signed-by=/etc/apt/keyrings/google.gpg] http://dl.google.com/linux/chrome/deb/ stable main" > /etc/apt/sources.list.d/google-chrome.list \
    && apt-get update \
    && apt-get install -y --no-install-recommends google-chrome-stable \
    && apt-get purge -y --auto-remove curl gnupg \
    && rm -rf /var/lib/apt/lists/*

# Environment for Selenium to find Chrome
ENV CHROME_BIN=/usr/bin/google-chrome \
    HEADLESS=true \
    MOBILE_DEVICE_NAME="iPhone X"

# Set workdir
WORKDIR /app

# Copy only requirements first to leverage Docker cache
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the project
COPY . .

# Default command runs all tests and produces Allure results in /app/allure-results
# You can override this at runtime, e.g., to run only UI tests: 
#   docker run --rm project-image pytest -m "ui" --alluredir allure-results
CMD ["pytest", "--alluredir", "allure-results"]
