#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────────
# deploy.sh — Run this on the VPS after every git pull
# Usage:  bash deploy.sh
# ─────────────────────────────────────────────────────────────────
set -e

echo "==> Pulling latest code..."
git pull origin main

echo "==> Installing/updating Python dependencies..."
source .venv/bin/activate
pip install -r requirements.txt --quiet

echo "==> Running database migrations..."
python manage.py migrate --noinput

echo "==> Collecting static files..."
python manage.py collectstatic --noinput

echo "==> Restarting Gunicorn..."
sudo systemctl restart gunicorn-nacos

echo "==> Reloading Nginx..."
sudo nginx -t && sudo systemctl reload nginx

echo ""
echo "✓ Deployment complete."
