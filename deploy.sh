#!/bin/bash

# Configuration (Edit these if you want, or just let gcloud ask you)
FUNCTION_NAME="mercadolibre-monitor"
REGION="us-central1"
RUNTIME="python311"
ENTRY_POINT="check_marketplace"

# Secrets (You should export these in your terminal before running this script)
# export TELEGRAM_TOKEN="YOUR_TOKEN"
# export TELEGRAM_CHAT_ID="YOUR_ID"
# export PRODUCT_QUERY="iphone 15 pro max"

echo "🚀 Deploying Cloud Function: $FUNCTION_NAME..."
echo "🔎 Query: $PRODUCT_QUERY"

gcloud functions deploy $FUNCTION_NAME \
  --runtime $RUNTIME \
  --trigger-http \
  --allow-unauthenticated \
  --entry-point $ENTRY_POINT \
  --region $REGION \
  --set-env-vars TELEGRAM_TOKEN="$TELEGRAM_TOKEN",TELEGRAM_CHAT_ID="$TELEGRAM_CHAT_ID",PRODUCT_QUERY="$PRODUCT_QUERY"

echo "✅ Deployment complete!"
