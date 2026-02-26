#!/bin/bash
# Hudson County Lead API - Daily Update
# Runs at 8 AM and 6 PM

cd /root/.openclaw/workspace

# Run the lead API generator
python3 hudson_lead_api.py >> /root/.openclaw/workspace/hudson_api_cron.log 2>&1

# Log completion
echo "$(date): Lead API updated" >> /root/.openclaw/workspace/hudson_api_cron.log
