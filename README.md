# Hudson County Real Estate Lead Intelligence

A complete lead generation and management system for Hudson County, NJ real estate.

## 🎯 Features

- **Automated Lead Scraping** - Scans ByOwner.com, Zillow FSBO, and more
- **Web Dashboard** - Beautiful, password-protected interface
- **JSON API** - Easy integration with your website
- **Lead Management** - Track status, notes, and contact info
- **Auto-Updates** - Runs twice daily via cron

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install scrapling
```

### 2. Run Scraper
```bash
python3 hudson_lead_api.py
```

### 3. View Dashboard
Open `dashboard/index.html` in your browser.
Password: `maximusefficiency123`

## 📁 Files

| File | Description |
|------|-------------|
| `hudson_lead_api.py` | Main scraper script |
| `dashboard/index.html` | Web dashboard |
| `hudson_leads_api.json` | JSON API output |
| `run_lead_api.sh` | Cron job script |

## 🌐 JSON API

The scraper generates `hudson_leads_api.json`:

```json
{
  "metadata": {
    "last_updated": "2026-02-26T22:44:30",
    "total_leads": 13,
    "new_leads": 13,
    "high_priority": 13
  },
  "leads": [
    {
      "id": "...",
      "platform": "ByOwner.com",
      "address": "16 Troy Street",
      "city": "Jersey City",
      "state": "NJ",
      "zip": "07307",
      "owner_name": "Contact via link",
      "phone": "See listing",
      "email": "See listing",
      "price": "Contact for price",
      "property_type": "Condo",
      "score": 4,
      "status": "new",
      "link": "https://www.byowner.com/..."
    }
  ]
}
```

## ⏰ Auto-Schedule

Cron job runs at 8 AM and 6 PM daily:
```bash
0 8,18 * * * /path/to/run_lead_api.sh
```

## 📝 Manual Usage

### Update a Lead
Edit `hudson_leads_api.json` or use SQLite:
```bash
sqlite3 hudson_leads.db
UPDATE leads SET status='contacted', phone='201-555-1234' WHERE lead_id='...';
```

### Add Notes
Click "Edit" in the dashboard to add owner info, price, notes.

## 🏠 Current Leads

- **ByOwner.com**: 9 FSBO listings
- **Zillow FSBO**: 4 FSBO listings
- **Total**: 13 high-priority leads

## 💡 How to Use

1. **Check Dashboard** - View all leads, filter by status
2. **Click "View"** - Opens listing page to get owner contact
3. **Click "Edit"** - Add owner name, phone, price, notes
4. **Export CSV** - Download for your CRM
5. **Track Status** - Mark as new/contacted/working/closed

## 🔒 Security

- Dashboard password protected
- Local SQLite database
- No external API keys needed

## 📞 Support

Built for Hudson County, NJ real estate teams.

---

*Last updated: 2026-02-26*
