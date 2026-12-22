#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────────
# deploy.sh — Run this on the VPS after every git pull
#
# Normal deploy:          bash deploy.sh
# First deploy (seed DB): bash deploy.sh --seed
# ─────────────────────────────────────────────────────────────────
set -e

SEED=false
for arg in "$@"; do
  [[ "$arg" == "--seed" ]] && SEED=true
done

echo "==> Pulling latest code..."
git pull origin main

echo "==> Installing/updating Python dependencies..."
source .venv/bin/activate
pip install -r requirements.txt --quiet

echo "==> Running database migrations..."
python manage.py migrate --noinput

echo "==> Collecting static files..."
python manage.py collectstatic --noinput

echo "==> Ensuring media directories exist with correct permissions..."
mkdir -p media/avatars media/covers media/posts media/stories \
         media/chat_images media/chat_voices media/comment_voices \
         media/group_covers media/group_posts media/elibrary
chown -R www-data:www-data media/
chmod -R 755 media/

if [ "$SEED" = true ]; then
  echo "==> Seeding e-library resources..."
  python manage.py seed_elibrary
fi

echo "==> Restarting Gunicorn..."
sudo systemctl restart gunicorn-nacos

echo "==> Reloading Nginx..."
sudo nginx -t && sudo systemctl reload nginx

echo ""
echo "✓ Deployment complete."
