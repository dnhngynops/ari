# Targeted URL Collection Strategy
## High-Quality Producer Data Collection

### 🎯 **OBJECTIVE**
Collect **~10 high-quality URLs per producer** instead of 40-50 mixed-quality URLs. Focus on URLs that contain the specific data points we need for extraction.

---

## 📊 **TARGET URL CATEGORIES**

### **🔥 CORE SOCIAL MEDIA PROFILES** 
*Limit: 1 URL per platform*

| Category | URL Pattern | Priority | Notes |
|----------|-------------|----------|-------|
| **Instagram** | `instagram.com/[producer_name]` | High | Main profile only, skip posts/reels |
| **Twitter/X** | `twitter.com/[producer_name]` or `x.com/[producer_name]` | High | Main profile page |
| **YouTube** | `youtube.com/channel/[id]` or `youtube.com/c/[name]` | High | Channel page, not individual videos |
| **TikTok** | `tiktok.com/@[producer_name]` | Medium | Profile page only |
| **SoundCloud** | `soundcloud.com/[producer_name]` | Medium | Main profile page |
| **LinkedIn** | `linkedin.com/in/[producer_name]` | Low | Professional profile |
| **Facebook** | `facebook.com/[producer_name]` | Low | Only if official page |

### **🎵 CREDIT SOURCES**
*Limit: 1 URL per source*

| Category | URL Pattern | Priority | Notes |
|----------|-------------|----------|-------|
| **Genius** | `genius.com/artists/[producer_name]` | High | Artist profile with credits |
| **AllMusic** | `allmusic.com/artist/[producer_name]` | High | Complete discography |
| **Discogs** | `discogs.com/artist/[id]-[producer_name]` | High | Detailed release info |
| **Spotify Credits** | `artists.spotify.com/[producer_name]` | High | Publisher information |
| **Muso.ai** | `credits.muso.ai/profile/[id]` | High | Professional credits |
| **ASCAP** | `ascap.com/repertory` results | Medium | Publishing info |
| **BMI** | `bmi.com/search` results | Medium | Publishing info |

### **🎧 DSP ARTIST PAGES**
*Limit: 1 URL per platform*

| Category | URL Pattern | Priority | Notes |
|----------|-------------|----------|-------|
| **Spotify Artist** | `open.spotify.com/artist/[id]` | High | Main artist page |
| **Apple Music Artist** | `music.apple.com/artist/[name]/[id]` | High | Artist profile |
| **YouTube Music** | `music.youtube.com/channel/[id]` | Medium | Artist channel |
| **Amazon Music** | `music.amazon.com/artists/[id]` | Low | If available |
| **Tidal** | `tidal.com/browse/artist/[id]` | Low | If available |

### **🎵 PRODUCER PLAYLISTS**
*Limit: 1 URL per platform*

| Category | URL Pattern | Priority | Notes |
|----------|-------------|----------|-------|
| **Spotify Producer Playlist** | `open.spotify.com/playlist/[id]` | High | "Produced by [Name]" curated playlists |
| **Apple Music Producer Playlist** | `music.apple.com/playlist/[id]` | High | Producer-curated or "Produced by" playlists |

### **📖 ESSENTIAL PAGES**
*Limit: 1 URL per type*

| Category | URL Pattern | Priority | Notes |
|----------|-------------|----------|-------|
| **Wikipedia** | `en.wikipedia.org/wiki/[producer_name]` | High | Biographical information |
| **Official Website** | `[producer_name].com` or similar | High | Personal/official site |

### **📰 PUBLICATIONS** 
*Limit: 2-4 URLs maximum*

| Priority | Publication Types | Examples |
|----------|------------------|----------|
| **High** | Major music publications | Complex, Billboard, Pitchfork, Rolling Stone |
| **Medium** | Music industry blogs | Hypebeast, XXL, The Source, AllHipHop |
| **Medium** | Podcast interviews | Music business podcasts, producer interviews |
| **Low** | General publications | Local newspapers, general entertainment |

### **🏢 MUSIC INDUSTRY ROSTERS**
*Limit: 1-2 URLs maximum*

| Category | URL Pattern | Priority | Notes |
|----------|-------------|----------|-------|
| **Management Company** | Company roster pages | High | Current management |
| **Record Label** | Label roster pages | High | Label affiliation |
| **Publishing Company** | Publisher roster pages | High | Publishing deals |
| **Booking Agency** | Agency roster pages | Medium | Live performance |

### **🔧 OTHER/MARKETPLACE**
*Limit: Very selective, 0-2 URLs*

| Category | URL Pattern | Priority | Notes |
|----------|-------------|----------|-------|
| **Professional Profiles** | Detailed service profiles | Low | Only if contains rich data |
| **Music Equipment** | Gear/setup profiles | Low | Only if producer-specific |

---

## 🚫 **URLS TO EXCLUDE**

### **Social Media Posts/Content**
- Individual Instagram posts/reels
- Individual tweets
- Individual YouTube videos
- Facebook posts/comments

### **Low-Value Pages**
- Generic search result pages
- Directory listings without content
- Broken/redirect pages
- Shopping/e-commerce (unless producer-specific)

### **Duplicate/Similar Content**
- Multiple URLs from same domain/platform
- Mirror/duplicate content
- Cached/archived versions

---

## 🎯 **SEARCH QUERY STRATEGY**

### **Phase 1: Proven Broad Discovery Queries** *(Primary)*
Use the original optimized queries that effectively find publishing deals and industry information:

```
"[producer_name] producer"
"[producer_name] producer publisher"  
"[producer_name] music producer publisher"
"[producer_name] producer publishing deal"
"[producer_name] producer manager"
```

**Benefits:**
- ✅ **Proven effective** for finding publishing information
- ✅ **Multi-category discovery** from single searches
- ✅ **Industry relationship focus**
- ✅ **Captures business/contract information**

### **Phase 2: Targeted Gap-Filling Queries** *(Only if needed)*
If specific categories are missing after Phase 1, use targeted searches:

```
# Social Media Targeting (if missing)
"[producer_name] instagram"
"[producer_name] site:twitter.com"
"[producer_name] site:youtube.com/channel"

# Credit Source Targeting (if missing)
"[producer_name] site:genius.com/artists"
"[producer_name] site:allmusic.com"
"[producer_name] site:discogs.com/artist"

# DSP Targeting (if missing)
"[producer_name] site:open.spotify.com/artist"
"[producer_name] site:music.apple.com"

# Producer Playlist Targeting (if missing)
"produced by [producer_name] site:open.spotify.com/playlist"
"[producer_name] playlist site:music.apple.com"

# Publication Targeting (if missing specific types)
"[producer_name] interview site:complex.com"
"[producer_name] producer site:billboard.com"
```

### **Hybrid Collection Process**
1. **Run Phase 1 queries** (5 broad searches)
2. **Classify and organize** results by category
3. **Identify missing categories** (if any)
4. **Run targeted Phase 2 queries** only for gaps
5. **Stop at 1 URL per category** (except publications/rosters)
6. **Apply quality validation** before storing

### **Quality Validation**
Before storing any URL, validate:
- ✅ Contains producer-specific content
- ✅ Not a generic/template page
- ✅ Accessible and functional
- ✅ Contains extractable data points

---

## 📈 **SUCCESS METRICS**

### **Per Producer Target**
- **Total URLs**: 10-14 (down from 40-50)
- **Core Categories**: 6-8 URLs
- **Producer Playlists**: 1-2 URLs
- **Publications**: 2-4 URLs  
- **Industry Connections**: 1-2 URLs

### **Quality Indicators**
- **Data Richness**: Each URL contains multiple extractable data points
- **Relevance**: 90%+ of URLs directly useful for extraction
- **Uniqueness**: No duplicate information across URLs
- **Freshness**: Active/current content preferred

---

## 🔄 **IMPLEMENTATION PHASES**

### **Phase 1: Core Collection**
Focus on high-priority categories:
- Social media profiles
- Credit sources  
- DSP artist pages
- Wikipedia/official sites

### **Phase 2: Publication Enhancement**
Add targeted publication searches:
- Major music publication interviews
- Industry-specific features
- Podcast appearances

### **Phase 3: Industry Connections**
Collect roster/relationship data:
- Management company rosters
- Label affiliations
- Publishing relationships

---

## 📝 **NOTES FOR ITERATION**

*This document is a living strategy guide. Add notes, adjustments, and refinements below:*

### **Potential Additions:**
- [ ] Streaming playlist curation pages
- [ ] Producer collaboration networks
- [ ] Music equipment/gear profiles
- [ ] Educational content (tutorials, courses)

### **Categories to Reconsider:**
- [ ] Local/regional publication priority
- [ ] Producer collective/group affiliations
- [ ] Music conference speaker profiles

### **Search Query Refinements:**
- [ ] Test effectiveness of site-specific searches
- [ ] Optimize for international producers
- [ ] Handle producer name variations/aliases

---

*Last Updated: January 23, 2025*
*Status: Draft - Ready for Review and Refinement* 