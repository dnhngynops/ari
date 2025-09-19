# File: publisher_core.config.py
# Purpose: Default values for publisher data

# Major music publishers with their name variations
DEFAULT_MAJOR_PUBLISHERS = {
    "Sony Music Publishing": ["Sony Music Publishing", "Sony/ATV", "Sony ATV", "Sony Music"],
    "Warner Chappell Music": ["Warner Chappell Music", "Warner Chappell", "Warner Music Group"],
    "Universal Music Publishing Group": ["Universal Music Publishing Group", "UMPG", "Universal Music", "UMG", "Universal Music Publishing"],
    "Concord Music Publishing": ["Concord Music Publishing", "Concord"],
    "Kobalt Music Group": ["Kobalt Music Group", "Kobalt Music", "Kobalt"],
    "Roc Nation": ["Roc Nation"],
    "Walt Disney Music Company": ["Walt Disney Music", "Disney Music"]
}

# Complete list of indie publishers from your original code
DEFAULT_INDIE_PUBLISHERS = {
    "Pulse Music Group": ["Pulse Music Group", "Pulse"],
    "Electric Feel": ["Electric Feel", "Electric Feel Publishing"],
    "Prescription Songs": ["Prescription Songs", "Rx", "Rx Songs"],
    "Big Deal Music": ["Big Deal Music"],
    "Runner Music": ["Runner Music"],
    "Big Loud": ["Big Loud"],
    "Avex": ["Avex", "Avex Music", "Avex Music Publishing"],
    "Downtown Music Publishing": ["Downtown Music Publishing", "Downtown Music"],
    "BMG Rights Management": ["BMG Rights Management", "BMG", "BMG Rights"],
    "Ultra": ['Ultra Music Publishing'],
    "Position Music": ["Position Music"],
    "Reservoir": ["Reservoir Media", "Reservoir"],
    "H HarbourView Equity Partners": ["H HarbourView Equity Partners"],
    "Peermusic": ["Peermusic"],
    "APG": ["APG", "ArtistPG", "Artist Publishing Group"],
    "Riser House Publishing": ["Riser House Publishing", "Riser House"],
    "Black River Publishing": ["Black River Publishing", "Black River"],
    "Liz Rose Music": ["Liz Rose Music"],
    "Tape Room Music": ["Tape Room Music", "Tape Room"],
    "Bigger Picture Entertainment": ["Bigger Picture Entertainment", "Bigger Picture"],
    "Creative Nation": ["Creative Nation"],
    "Superreal Publishing" : ["Superreal"],
    "Downtown Music Publishing" : ["Downtown Music"],
    "Livelihood Music Company" : ["Livelihood Music"],
    "Combustion Music" : ["Combustion Music"]
}

# Domains to exclude from search results (like social media sites)
DEFAULT_EXCLUDED_DOMAINS = [
    'wikipedia.org', 'allmusic.com', 'discogs.com', 'instagram.com', 'facebook.com', 
    'twitter.com', 'youtube.com', 'genius.com', 'last.fm', 'tiktok.com',
    'linkedin.com', 'github.com', 'medium.com', 'tumblr.com', 'pinterest.com',
    'reddit.com', 'quora.com', 'goodreads.com', 'imdb.com', 'yelp.com', 
    'soundbetter.com', 'easysong.com', 'rateyourmusic.com', 'fandom.com', 
    'jaxsta.com', 'musicbrainz.org', 'creativecommunityforpeace.com', 'muso.ai', 'qobuz.com'
]

# Music industry publication websites (considered more reliable sources)
DEFAULT_MUSIC_PUBLICATION_DOMAINS = [
    'musicbusinessworldwide.com', 'billboard.com', 'rollingstone.com',
    'variety.com', 'hollywoodreporter.com', 'hitsdailydouble.com',
    'digitalmusicnews.com', 'musicrow.com'
]