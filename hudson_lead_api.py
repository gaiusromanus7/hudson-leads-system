#!/usr/bin/env python3
"""
Hudson County Lead Intelligence - JSON API Generator
Creates dynamic JSON files for website integration
Updates via cron job
"""

import json
import sqlite3
import hashlib
import re
import time
from datetime import datetime
from urllib.parse import urlencode

from scrapling import Fetcher

DB_PATH = "/root/.openclaw/workspace/hudson_leads.db"
LEADS_JSON = "/root/.openclaw/workspace/hudson_leads.json"
LEADS_API_JSON = "/root/.openclaw/workspace/hudson_leads_api.json"

class LeadAPIGenerator:
    def __init__(self):
        Fetcher.configure(huge_tree=True, adaptive=True)
        self.fetcher = Fetcher()
        self.init_database()
    
    def init_database(self):
        """Initialize database"""
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS leads (
                lead_id TEXT PRIMARY KEY,
                platform TEXT,
                address TEXT,
                city TEXT,
                state TEXT,
                zip_code TEXT,
                owner_name TEXT,
                phone TEXT,
                email TEXT,
                price TEXT,
                beds TEXT,
                baths TEXT,
                sqft TEXT,
                days_on_market INTEGER,
                property_type TEXT,
                description TEXT,
                notes TEXT,
                link TEXT,
                intent TEXT,
                lead_score INTEGER,
                status TEXT DEFAULT 'new',
                first_seen TEXT,
                last_updated TEXT,
                contacted BOOLEAN DEFAULT 0,
                contact_date TEXT,
                response TEXT
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def generate_lead_id(self, platform, url):
        """Generate unique ID"""
        return hashlib.md5(f"{platform}:{url}".encode()).hexdigest()
    
    def parse_address_from_url(self, url, city):
        """Extract address from URL slug"""
        try:
            # URL format: .../city/address-slug-id
            parts = url.split('/')
            if len(parts) >= 4:
                slug = parts[-1].rsplit('-', 1)[0]  # Remove ID
                address = slug.replace('-', ' ').title()
                
                # Try to extract ZIP
                zip_match = re.search(r'Nj\s*(\d{5})', address)
                zip_code = zip_match.group(1) if zip_match else ''
                
                return {
                    'address': address,
                    'city': city,
                    'state': 'NJ',
                    'zip_code': zip_code
                }
        except:
            pass
        
        return {'address': '', 'city': city, 'state': 'NJ', 'zip_code': ''}
    
    def scrape_byowner(self):
        """Scrape ByOwner.com"""
        leads = []
        url = "https://www.byowner.com/county/new-jersey/hudson"
        
        try:
            print("   Scraping ByOwner.com...")
            page = self.fetcher.get(url)
            
            property_patterns = ['/condo/', '/house/', '/townhouse/', '/land/', '/multi-family/']
            seen = set()
            
            for a in page.css('a'):
                href = a.attrib.get('href', '')
                if any(p in href for p in property_patterns) and href not in seen:
                    seen.add(href)
                    
                    parts = href.split('/')
                    if len(parts) >= 4:
                        address_slug = parts[-1].rsplit('-', 1)[0]
                        address = address_slug.replace('-', ' ').title()
                        city = parts[-2].replace('-', ' ').title()
                    else:
                        continue
                    
                    full_url = href if href.startswith('http') else f"https://www.byowner.com{href}"
                    lead_id = self.generate_lead_id('ByOwner.com', full_url)
                    
                    # Parse address components
                    addr_parts = self.parse_address_from_url(full_url, city)
                    
                    lead_data = {
                        'lead_id': lead_id,
                        'platform': 'ByOwner.com',
                        'address': addr_parts['address'] or address,
                        'city': addr_parts['city'],
                        'state': addr_parts['state'],
                        'zip_code': addr_parts['zip_code'],
                        'owner_name': '',
                        'phone': '',
                        'email': '',
                        'price': '',
                        'beds': '',
                        'baths': '',
                        'sqft': '',
                        'days_on_market': None,
                        'property_type': 'Condo' if '/condo/' in href else 'House' if '/house/' in href else 'Townhouse' if '/townhouse/' in href else '',
                        'description': '',
                        'notes': f"FSBO listing. Visit link to get owner contact info.",
                        'link': full_url,
                        'intent': 'seller',
                        'lead_score': 4,
                        'status': 'new'
                    }
                    
                    leads.append(lead_data)
                    
        except Exception as e:
            print(f"   ByOwner error: {e}")
        
        print(f"   ✓ {len(leads)} leads found")
        return leads
    
    def scrape_zillow(self):
        """Scrape Zillow FSBO"""
        leads = []
        url = "https://www.zillow.com/hudson-county-nj/fsbo/"
        
        try:
            print("   Scraping Zillow FSBO...")
            page = self.fetcher.get(url)
            
            for item in page.css('a[href*="/homedetails/"]')[:20]:
                href = item.attrib.get('href', '')
                if not href:
                    continue
                
                full_url = href if href.startswith('http') else f"https://www.zillow.com{href}"
                lead_id = self.generate_lead_id('Zillow', full_url)
                
                # Try to extract address from URL
                # Format: /homedetails/123-Main-St-City-NJ/...
                address_match = re.search(r'/homedetails/([^/]+)', href)
                if address_match:
                    addr_slug = address_match.group(1).replace('-', ' ').title()
                else:
                    addr_slug = "Property"
                
                lead_data = {
                    'lead_id': lead_id,
                    'platform': 'Zillow FSBO',
                    'address': addr_slug,
                    'city': 'Hudson County',
                    'state': 'NJ',
                    'zip_code': '',
                    'owner_name': '',
                    'phone': '',
                    'email': '',
                    'price': '',
                    'beds': '',
                    'baths': '',
                    'sqft': '',
                    'days_on_market': None,
                    'property_type': '',
                    'description': '',
                    'notes': f"FSBO on Zillow. Click link to view price and contact owner.",
                    'link': full_url,
                    'intent': 'seller',
                    'lead_score': 4,
                    'status': 'new'
                }
                
                leads.append(lead_data)
                    
        except Exception as e:
            print(f"   Zillow error: {e}")
        
        print(f"   ✓ {len(leads)} leads found")
        return leads
    
    def save_leads(self, leads):
        """Save leads to database"""
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        new_count = 0
        now = datetime.now().isoformat()
        
        for lead in leads:
            # Check if exists
            cursor.execute("SELECT lead_id, first_seen FROM leads WHERE lead_id = ?", (lead['lead_id'],))
            existing = cursor.fetchone()
            
            if existing:
                # Update last_updated only
                cursor.execute('''
                    UPDATE leads SET last_updated = ? WHERE lead_id = ?
                ''', (now, lead['lead_id']))
            else:
                # Insert new
                cursor.execute('''
                    INSERT INTO leads (
                        lead_id, platform, address, city, state, zip_code,
                        owner_name, phone, email, price, beds, baths, sqft,
                        days_on_market, property_type, description, notes, link,
                        intent, lead_score, status, first_seen, last_updated
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    lead['lead_id'], lead['platform'], lead['address'],
                    lead['city'], lead['state'], lead['zip_code'],
                    lead['owner_name'], lead['phone'], lead['email'],
                    lead['price'], lead['beds'], lead['baths'], lead['sqft'],
                    lead['days_on_market'], lead['property_type'], lead['description'],
                    lead['notes'], lead['link'], lead['intent'], lead['lead_score'],
                    lead['status'], now, now
                ))
                new_count += 1
        
        conn.commit()
        conn.close()
        
        return new_count
    
    def generate_json_api(self):
        """Generate JSON files for website"""
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Get all leads
        cursor.execute('''
            SELECT * FROM leads 
            ORDER BY lead_score DESC, first_seen DESC
        ''')
        
        columns = [description[0] for description in cursor.description]
        leads = [dict(zip(columns, row)) for row in cursor.fetchall()]
        
        conn.close()
        
        now = datetime.now().isoformat()
        
        # Simple JSON for website
        simple_leads = []
        for lead in leads:
            simple_leads.append({
                'id': lead['lead_id'],
                'platform': lead['platform'],
                'address': lead['address'],
                'city': lead['city'],
                'state': lead['state'],
                'zip': lead['zip_code'],
                'owner_name': lead['owner_name'] or 'Contact via link',
                'phone': lead['phone'] or 'See listing',
                'email': lead['email'] or 'See listing',
                'price': lead['price'] or 'Contact for price',
                'beds': lead['beds'] or '',
                'baths': lead['baths'] or '',
                'sqft': lead['sqft'] or '',
                'property_type': lead['property_type'] or '',
                'days_on_market': lead['days_on_market'],
                'notes': lead['notes'],
                'link': lead['link'],
                'score': lead['lead_score'],
                'status': lead['status'],
                'first_seen': lead['first_seen'],
                'last_updated': lead['last_updated']
            })
        
        # API JSON with metadata
        api_data = {
            'metadata': {
                'last_updated': now,
                'total_leads': len(leads),
                'new_leads': sum(1 for l in leads if l['status'] == 'new'),
                'contacted': sum(1 for l in leads if l['contacted']),
                'high_priority': sum(1 for l in leads if l['lead_score'] >= 4)
            },
            'leads': simple_leads
        }
        
        with open(LEADS_API_JSON, 'w') as f:
            json.dump(api_data, f, indent=2)
        
        # Simple JSON
        with open(LEADS_JSON, 'w') as f:
            json.dump({
                'last_updated': now,
                'count': len(simple_leads),
                'leads': simple_leads
            }, f, indent=2)
        
        print(f"   ✓ JSON updated: {len(leads)} leads ({sum(1 for l in leads if l['status'] == 'new')} new)")
    
    def run_scan(self):
        """Run full scan"""
        print("="*60)
        print("🚀 HUDSON COUNTY LEAD API GENERATOR")
        print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*60)
        
        all_leads = []
        
        # Scrape sources
        leads = self.scrape_byowner()
        all_leads.extend(leads)
        time.sleep(2)
        
        leads = self.scrape_zillow()
        all_leads.extend(leads)
        
        # Save to database
        print("\n💾 Saving to database...")
        new_count = self.save_leads(all_leads)
        
        # Generate JSON
        print("\n📄 Generating JSON API...")
        self.generate_json_api()
        
        print("\n" + "="*60)
        print(f"✅ SCAN COMPLETE")
        print(f"📈 Total leads: {len(all_leads)}")
        print(f"🆕 New leads: {new_count}")
        print(f"📁 API: {LEADS_API_JSON}")
        print(f"📁 Simple: {LEADS_JSON}")
        print("="*60)
        
        return {
            'total': len(all_leads),
            'new': new_count
        }


def main():
    generator = LeadAPIGenerator()
    generator.run_scan()

if __name__ == "__main__":
    main()
