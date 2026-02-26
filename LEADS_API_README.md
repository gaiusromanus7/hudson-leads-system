# Hudson County Real Estate Leads API

## 📁 JSON Files

### 1. **hudson_leads_api.json** (Recommended)
Full API with metadata:
```json
{
  "metadata": {
    "last_updated": "2026-02-26T22:44:30",
    "total_leads": 13,
    "new_leads": 13,
    "contacted": 0,
    "high_priority": 13
  },
  "leads": [...]
}
```

### 2. **hudson_leads.json** (Simple)
Basic lead list without metadata.

---

## 🔗 Lead Object Structure

```json
{
  "id": "unique-lead-id",
  "platform": "ByOwner.com | Zillow FSBO",
  "address": "123 Main St",
  "city": "Jersey City",
  "state": "NJ",
  "zip": "07307",
  "owner_name": "Contact via link",
  "phone": "See listing",
  "email": "See listing",
  "price": "Contact for price",
  "beds": "",
  "baths": "",
  "sqft": "",
  "property_type": "Condo | House | Townhouse",
  "days_on_market": null,
  "notes": "FSBO listing...",
  "link": "https://www.byowner.com/...",
  "score": 4,
  "status": "new | contacted | working | closed",
  "first_seen": "2026-02-26T22:44:30",
  "last_updated": "2026-02-26T22:44:30"
}
```

---

## 🌐 Connect to Your Website

### Option 1: Static JSON (Simplest)
Copy `hudson_leads_api.json` to your website's public folder:
```bash
# Add to your deploy script
cp /root/.openclaw/workspace/hudson_leads_api.json /var/www/your-site/leads.json
```

Then fetch in JavaScript:
```javascript
fetch('/leads.json')
  .then(r => r.json())
  .then(data => {
    console.log(`Total leads: ${data.metadata.total_leads}`);
    data.leads.forEach(lead => {
      console.log(`${lead.address} - ${lead.city}`);
    });
  });
```

### Option 2: Live API Endpoint (Node.js/Express)
```javascript
const express = require('express');
const fs = require('fs');
const app = express();

app.get('/api/leads', (req, res) => {
  const leads = JSON.parse(fs.readFileSync('/root/.openclaw/workspace/hudson_leads_api.json'));
  res.json(leads);
});

app.listen(3000);
```

### Option 3: Python Flask API
```python
from flask import Flask, jsonify
import json

app = Flask(__name__)

@app.route('/api/leads')
def get_leads():
    with open('/root/.openclaw/workspace/hudson_leads_api.json') as f:
        return jsonify(json.load(f))

if __name__ == '__main__':
    app.run(debug=True)
```

### Option 4: React Component
```jsx
import { useState, useEffect } from 'react';

function LeadsTable() {
  const [leads, setLeads] = useState([]);
  const [meta, setMeta] = useState({});

  useEffect(() => {
    fetch('/hudson_leads_api.json')
      .then(r => r.json())
      .then(data => {
        setMeta(data.metadata);
        setLeads(data.leads);
      });
  }, []);

  return (
    <div>
      <h2>Hudson County FSBO Leads ({meta.total_leads})</h2>
      <table>
        <thead>
          <tr>
            <th>Address</th>
            <th>City</th>
            <th>Type</th>
            <th>Score</th>
            <th>Link</th>
          </tr>
        </thead>
        <tbody>
          {leads.map(lead => (
            <tr key={lead.id}>
              <td>{lead.address}</td>
              <td>{lead.city}</td>
              <td>{lead.property_type}</td>
              <td>{lead.score}/5</td>
              <td><a href={lead.link} target="_blank">View</a></td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
```

---

## 📝 Manual Data Entry

Since FSBO sites hide owner contact info, you'll need to manually update the JSON after contacting:

### Update a Lead:
```bash
# Edit the JSON file
nano /root/.openclaw/workspace/hudson_leads_api.json
```

Or use the database directly:
```bash
sqlite3 /root/.openclaw/workspace/hudson_leads.db
```

```sql
-- Update contact info
UPDATE leads 
SET owner_name = 'John Smith',
    phone = '201-555-1234',
    email = 'john@email.com',
    price = '$450,000',
    status = 'contacted',
    contacted = 1,
    contact_date = '2026-02-26'
WHERE lead_id = 'your-lead-id';
```

---

## ⏰ Auto-Update Schedule

Cron job runs twice daily:
- **8:00 AM** — Morning scan
- **6:00 PM** — Evening scan

To change schedule:
```bash
crontab -e
```

---

## 📊 Current Stats

Run dashboard anytime:
```bash
python3 /root/.openclaw/workspace/leads_dashboard.py
```

---

## 🔧 Files

| File | Purpose |
|------|---------|
| `hudson_lead_api.py` | Main scraper & API generator |
| `hudson_leads_api.json` | Full API with metadata |
| `hudson_leads.json` | Simple lead list |
| `hudson_leads.db` | SQLite database |
| `run_lead_api.sh` | Cron job script |

---

## 💡 Tips

1. **Owner Info**: Click the `link` to get phone/email from listing page
2. **Price**: Usually shown on listing page after clicking
3. **Days on Market**: Check listing date on the platform
4. **Status Updates**: Change `status` to `contacted` after reaching out

---

*Last updated: 2026-02-26*
