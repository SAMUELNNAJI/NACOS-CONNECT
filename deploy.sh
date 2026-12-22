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

# Gunicorn and the web server can use different users on Ubuntu/Debian and
# RHEL/CentOS/Rocky hosts. Detect the Gunicorn service user and available web
# group instead of assuming Ubuntu's www-data account.
APP_USER="$(systemctl show gunicorn-nacos -p User --value 2>/dev/null || true)"
if [ -z "$APP_USER" ] || [ "$APP_USER" = "nobody" ] || [ "$APP_USER" = "root" ]; then
    APP_USER="${SUDO_USER:-$(id -un)}"
fi
WEB_GROUP=""
for candidate in nginx apache www-data; do
    if getent group "$candidate" >/dev/null 2>&1; then
        WEB_GROUP="$candidate"
        break
    fi
done
if [ -z "$WEB_GROUP" ]; then
    WEB_GROUP="$(id -gn "$APP_USER")"
fi
chown -R "$APP_USER:$WEB_GROUP" media/
find media/ -type d -exec chmod 2775 {} +
find media/ -type f -exec chmod 664 {} +

if [ "$SEED" = true ]; then
  echo "==> Seeding e-library resources..."
  python manage.py seed_elibrary
fi

echo "==> Restarting Gunicorn..."
sudo systemctl restart gunicorn-nacos

echo "==> Reloading Nginx..."
# Profile, cover, post and story uploads can exceed Nginx's default 1 MB limit.
if command -v nginx >/dev/null 2>&1; then
    sudo mkdir -p /etc/nginx/conf.d
    printf 'client_max_body_size 20m;\n' | sudo tee /etc/nginx/conf.d/nacos-upload.conf >/dev/null
fi
sudo nginx -t && sudo systemctl reload nginx

echo ""
echo "✓ Deployment complete."
