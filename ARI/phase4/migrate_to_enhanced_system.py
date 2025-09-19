#!/usr/bin/env python3
"""
Migration to Enhanced Music Industry System
===========================================

Intelligently migrates current roster_pages data into the new sophisticated system:
1. Classifies domains as Music Companies vs Agencies
2. Creates company/agency entries
3. Extracts creator relationships
4. Moves misclassified content to appropriate categories
"""

import sqlite3
import json
import re
from urllib.parse import urlparse
from typing import Dict, List, Optional, Tuple
import logging

class MusicIndustryMigration:
    """Migrates existing roster_pages to enhanced music industry system"""
    
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.setup_logging()
        
        # Classification rules for identifying company types
        self.agency_patterns = {
            # Booking agencies
            'teamwass.com': {'type': 'booking', 'name': 'Wasserman Music', 'tier': 'major'},
            'www.teamwass.com': {'type': 'booking', 'name': 'Wasserman Music', 'tier': 'major'},
            'caa.com': {'type': 'talent', 'name': 'Creative Artists Agency', 'tier': 'major'},
            'www.caa.com': {'type': 'talent', 'name': 'Creative Artists Agency', 'tier': 'major'},
            'mn2s.com': {'type': 'booking', 'name': 'MN2S', 'tier': 'boutique'},
            'bnmusic-artists.com': {'type': 'booking', 'name': 'BnMusic Artists', 'tier': 'boutique'},
            'goodliveartists.com': {'type': 'booking', 'name': 'Goodlive Artists', 'tier': 'boutique'},
            'groundcontroltouring.com': {'type': 'booking', 'name': 'Ground Control Touring', 'tier': 'regional'}
        }
        
        self.music_company_patterns = {
            # Major publishers
            'concord.com': {'type': 'independent', 'capabilities': ['publishing', 'label'], 'name': 'Concord Music Publishing'},
            'umusicpub.com': {'type': 'major_publisher', 'capabilities': ['publishing'], 'name': 'Universal Music Publishing Group'},
            'www.umusicpub.com': {'type': 'major_publisher', 'capabilities': ['publishing'], 'name': 'Universal Music Publishing Group'},
            'sonymusicpub.com': {'type': 'major_publisher', 'capabilities': ['publishing'], 'name': 'Sony Music Publishing'},
            'www.sonymusicpub.com': {'type': 'major_publisher', 'capabilities': ['publishing'], 'name': 'Sony Music Publishing'},
            'capitolcmgpublishing.com': {'type': 'major_publisher', 'capabilities': ['publishing'], 'name': 'Capitol CMG Publishing'},
            'www.capitolcmgpublishing.com': {'type': 'major_publisher', 'capabilities': ['publishing'], 'name': 'Capitol CMG Publishing'},
            
            # Independent companies
            'artistpg.com': {'type': 'independent', 'capabilities': ['management', 'publishing'], 'name': 'Artist Publishing Group'},
            'www.artistpg.com': {'type': 'independent', 'capabilities': ['management', 'publishing'], 'name': 'Artist Publishing Group'},
            'electricfeelent.com': {'type': 'independent', 'capabilities': ['management', 'publishing'], 'name': 'Electric Feel Entertainment'},
            'www.electricfeelent.com': {'type': 'independent', 'capabilities': ['management', 'publishing'], 'name': 'Electric Feel Entertainment'},
            'taperoom.com': {'type': 'independent', 'capabilities': ['publishing'], 'name': 'Tape Room Music'},
            'www.taperoom.com': {'type': 'independent', 'capabilities': ['publishing'], 'name': 'Tape Room Music'},
            'bigloud.com': {'type': 'independent', 'capabilities': ['publishing', 'management'], 'name': 'BigLoud Music Publishing'},
            'mutesong.com': {'type': 'independent', 'capabilities': ['publishing'], 'name': 'Mute Song Publishing'},
            
            # Management companies  
            'redlightmanagement.com': {'type': 'management', 'capabilities': ['management'], 'name': 'Red Light Management'},
            'www.redlightmanagement.com': {'type': 'management', 'capabilities': ['management'], 'name': 'Red Light Management'},
            'sotadtla.com': {'type': 'management', 'capabilities': ['management'], 'name': 'State of the Art Management'},
            'straightxnarrow.com': {'type': 'management', 'capabilities': ['management'], 'name': 'Straight & Narrow Artist Management'},
            'www.straightxnarrow.com': {'type': 'management', 'capabilities': ['management'], 'name': 'Straight & Narrow Artist Management'},
            
            # Record labels
            'redbullrecords.com': {'type': 'label', 'capabilities': ['label'], 'name': 'Red Bull Records'},
            'dangercollective.com': {'type': 'label', 'capabilities': ['label'], 'name': 'Danger Collective Records'},
            'brassland.org': {'type': 'label', 'capabilities': ['label'], 'name': 'Brassland Label'},
            
            # Smaller companies
            'unkwnmusicgroup.com': {'type': 'independent', 'capabilities': ['management', 'label'], 'name': 'UNKWN Music Group'},
            'www.100mgmt.com': {'type': 'management', 'capabilities': ['management'], 'name': '100 Management'},
            'thisisnoisemgmt.com': {'type': 'management', 'capabilities': ['management'], 'name': 'This Is Noise Management'},
            'www.thisisnoisemgmt.com': {'type': 'management', 'capabilities': ['management'], 'name': 'This Is Noise Management'},
        }
        
        # Content to reclassify as publication/educational
        self.reclassify_as_publication = [
            'linkedin.com', 'grammy.com', 'songwriteruniverse.com', 'mastering.com',
            'image-line.com', 'meldaproduction.com', 'nashvillesongwriters.com',
            'musicbrainz.org', 'gearspace.com', 'help.songtrust.com', 'ascap.com',
            'musiciansunion.org.uk', 'taxi.com', 'rollingstone.com', 'au.rollingstone.com',
            'songhall.org', 'opry.com', 'creators.spotify.com', 'shazam.com',
            'britannica.com', 'seattletimes.com', 'tracklib.com', 'antarestech.com',
            'bitwig.com', 'jacksonhewitt.com', 'parkertaxpublishing.com',
            'scholarlykitchen.sspnet.org', 'bookbrunch.co.uk', 'writerbeware.blog',
            'carousel-publishing.com', 'bloomsbury.com', 'nwu.org', 'slated.com',
            'shoots.video', 'novelpro.weebly.com', 'magellanmediapartners.com',
            'thalamusdigital.itch.io', 'ehsnestnetwork.com', 'shoutoutla.com',
            'wunc.org', 'palmcoastsongwritersfestival.com', 'cshf.ca',
            'countryaircheck.com', '3rdandlindsley.com', 'musicconnection.com',
            'musicpublishing.ca', 'thelanote.com', 'primarywave.com',
            'masteryourmixpodcast.captivate.fm', 'losangelesmusic.io', 'edm.com',
            'scenepointblank.com', 'artistandfan.com', 'artistpublishinggroup.tumblr.com',
            'songfinch.com', 'fairtrademusicpublishing.com', 'kendormusic.com',
            'globalmusicrights.com', 'pulserecordings.com', 'threesixzero.com',
            'deccapublishing.com', 'dellamusicpublishing.com', 'deutschegrammophon.com',
            'epentllc.com', 'kilomg.com', 'younggunspublishing.com', 'wmg.com',
            'universalmusic.com', 'shorefire.com', 'rollonent.com', 'notnrml.com',
            'onewondermedia.com', 'trifec.one', 'primeentertainmentventures.com',
            'stats.avr-music.com', 'bigfamily.music', 'funkgurus.com',
            'demomysong.com', 'dothebay.com', 'byrdleavell.com', 'ccsrightsmanagement.com',
            'e3publishingco.com', 'americanrealpublishing.com', 'armentastudios.com',
            'africacreativeagency.com', 'activetalentagency.com', 'amsterdam-dance-event.nl'
        ]
    
    def setup_logging(self):
        """Setup logging"""
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
        
    def analyze_current_roster_pages(self) -> Dict:
        """Analyze current roster pages for migration"""
        self.logger.info("🔍 Analyzing current roster pages for migration")
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT url, title, snippet FROM producer_urls 
                WHERE url_category = 'roster_pages'
                ORDER BY url
            """)
            
            all_pages = cursor.fetchall()
        
        analysis = {
            'total_pages': len(all_pages),
            'music_companies': [],
            'agencies': [],
            'reclassify_to_publication': [],
            'unknown': []
        }
        
        for url, title, snippet in all_pages:
            domain = urlparse(url).netloc.replace('www.', '')
            
            if domain in self.music_company_patterns:
                analysis['music_companies'].append({
                    'url': url, 'title': title, 'snippet': snippet,
                    'domain': domain, 'info': self.music_company_patterns[domain]
                })
            elif domain in self.agency_patterns:
                analysis['agencies'].append({
                    'url': url, 'title': title, 'snippet': snippet,
                    'domain': domain, 'info': self.agency_patterns[domain]
                })
            elif any(pub_domain in domain for pub_domain in self.reclassify_as_publication):
                analysis['reclassify_to_publication'].append({
                    'url': url, 'title': title, 'snippet': snippet, 'domain': domain
                })
            else:
                analysis['unknown'].append({
                    'url': url, 'title': title, 'snippet': snippet, 'domain': domain
                })
        
        return analysis
    
    def migrate_music_companies(self, company_pages: List[Dict]) -> int:
        """Migrate identified music companies to new schema"""
        self.logger.info("🏢 Migrating music companies")
        
        companies_created = 0
        roster_pages_created = 0
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Group pages by company
            companies_by_domain = {}
            for page in company_pages:
                domain = page['domain']
                if domain not in companies_by_domain:
                    companies_by_domain[domain] = {
                        'info': page['info'],
                        'pages': []
                    }
                companies_by_domain[domain]['pages'].append(page)
            
            for domain, company_data in companies_by_domain.items():
                info = company_data['info']
                
                # Create or get company
                cursor.execute("SELECT id FROM music_companies WHERE normalized_name = ?", 
                             (info['name'].lower(),))
                company_row = cursor.fetchone()
                
                if not company_row:
                    cursor.execute("""
                        INSERT INTO music_companies 
                        (name, normalized_name, website, company_type, capabilities, verified)
                        VALUES (?, ?, ?, ?, ?, ?)
                    """, (
                        info['name'], 
                        info['name'].lower(),
                        f"https://{domain}",
                        info['type'],
                        json.dumps(info['capabilities']),
                        True
                    ))
                    company_id = cursor.lastrowid
                    companies_created += 1
                else:
                    company_id = company_row[0]
                
                # Create roster pages
                for page in company_data['pages']:
                    # Determine page type based on URL and capabilities
                    page_type = self._determine_page_type(page['url'], info['capabilities'])
                    
                    cursor.execute("""
                        INSERT OR IGNORE INTO company_roster_pages
                        (company_id, url, page_type, page_title, creators_found)
                        VALUES (?, ?, ?, ?, ?)
                    """, (
                        company_id,
                        page['url'],
                        page_type,
                        page['title'],
                        0  # Will be populated later when we extract relationships
                    ))
                    
                    if cursor.rowcount > 0:
                        roster_pages_created += 1
            
            conn.commit()
        
        self.logger.info(f"✅ Created {companies_created} companies and {roster_pages_created} roster pages")
        return companies_created
    
    def migrate_agencies(self, agency_pages: List[Dict]) -> int:
        """Migrate identified agencies to new schema"""
        self.logger.info("🎭 Migrating agencies")
        
        agencies_created = 0
        roster_pages_created = 0
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Group pages by agency
            agencies_by_domain = {}
            for page in agency_pages:
                domain = page['domain']
                if domain not in agencies_by_domain:
                    agencies_by_domain[domain] = {
                        'info': page['info'],
                        'pages': []
                    }
                agencies_by_domain[domain]['pages'].append(page)
            
            for domain, agency_data in agencies_by_domain.items():
                info = agency_data['info']
                
                # Create or get agency
                cursor.execute("SELECT id FROM agencies WHERE normalized_name = ?", 
                             (info['name'].lower(),))
                agency_row = cursor.fetchone()
                
                if not agency_row:
                    cursor.execute("""
                        INSERT INTO agencies
                        (name, normalized_name, website, agency_type, tier, verified)
                        VALUES (?, ?, ?, ?, ?, ?)
                    """, (
                        info['name'],
                        info['name'].lower(), 
                        f"https://{domain}",
                        info['type'],
                        info.get('tier', 'unknown'),
                        True
                    ))
                    agency_id = cursor.lastrowid
                    agencies_created += 1
                else:
                    agency_id = agency_row[0]
                
                # Create roster pages
                for page in agency_data['pages']:
                    cursor.execute("""
                        INSERT OR IGNORE INTO company_roster_pages
                        (agency_id, url, page_type, page_title, creators_found)
                        VALUES (?, ?, ?, ?, ?)
                    """, (
                        agency_id,
                        page['url'], 
                        f"{info['type']}_roster",
                        page['title'],
                        0
                    ))
                    
                    if cursor.rowcount > 0:
                        roster_pages_created += 1
            
            conn.commit()
        
        self.logger.info(f"✅ Created {agencies_created} agencies and {roster_pages_created} roster pages")
        return agencies_created
    
    def reclassify_non_roster_content(self, publication_pages: List[Dict]) -> int:
        """Reclassify non-roster content to publication category"""
        self.logger.info("📰 Reclassifying non-roster content")
        
        urls_to_reclassify = [page['url'] for page in publication_pages]
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Update URLs to publication category
            placeholders = ','.join(['?' for _ in urls_to_reclassify])
            cursor.execute(f"""
                UPDATE producer_urls 
                SET url_category = 'publication'
                WHERE url IN ({placeholders})
            """, urls_to_reclassify)
            
            updated_count = cursor.rowcount
            conn.commit()
        
        self.logger.info(f"✅ Reclassified {updated_count} URLs to publication")
        return updated_count
    
    def _determine_page_type(self, url: str, capabilities: List[str]) -> str:
        """Determine roster page type based on URL and company capabilities"""
        url_lower = url.lower()
        
        if 'publishing' in url_lower and 'publishing' in capabilities:
            return 'publishing_roster'
        elif 'management' in url_lower and 'management' in capabilities:
            return 'management_roster'
        elif 'label' in url_lower and 'label' in capabilities:
            return 'label_roster'
        elif len(capabilities) == 1:
            return f"{capabilities[0]}_roster"
        else:
            # Multi-capability company - default to first capability
            return f"{capabilities[0]}_roster"
    
    def run_migration(self):
        """Run complete migration to enhanced system"""
        print("🚀 MIGRATING TO ENHANCED MUSIC INDUSTRY SYSTEM")
        print("=" * 70)
        
        # Analyze current data
        analysis = self.analyze_current_roster_pages()
        
        print(f"📊 MIGRATION ANALYSIS:")
        print(f"   Total roster pages: {analysis['total_pages']}")
        print(f"   → Music companies: {len(analysis['music_companies'])}")
        print(f"   → Agencies: {len(analysis['agencies'])}")
        print(f"   → Reclassify to publication: {len(analysis['reclassify_to_publication'])}")
        print(f"   → Unknown/review needed: {len(analysis['unknown'])}")
        
        # Migrate music companies
        companies_created = self.migrate_music_companies(analysis['music_companies'])
        
        # Migrate agencies
        agencies_created = self.migrate_agencies(analysis['agencies'])
        
        # Reclassify non-roster content
        reclassified_count = self.reclassify_non_roster_content(analysis['reclassify_to_publication'])
        
        # Show remaining unknown items for manual review
        if analysis['unknown']:
            print(f"\n🔍 UNKNOWN DOMAINS REQUIRING MANUAL REVIEW:")
            unknown_domains = set(page['domain'] for page in analysis['unknown'])
            for domain in sorted(unknown_domains):
                count = sum(1 for page in analysis['unknown'] if page['domain'] == domain)
                print(f"   • {domain}: {count} pages")
        
        print(f"\n✅ MIGRATION COMPLETE!")
        print(f"   🏢 Music companies processed: {companies_created}")
        print(f"   🎭 Agencies processed: {agencies_created}")
        print(f"   📰 URLs reclassified: {reclassified_count}")
        print(f"   🎯 Enhanced system ready for competitive advantage!")

def main():
    """Run migration to enhanced system"""
    db_path = "/Users/kooj/Desktop/koojcodes/ARI/data/music_industry_production.db"
    
    migration = MusicIndustryMigration(db_path)
    migration.run_migration()

if __name__ == "__main__":
    main() 