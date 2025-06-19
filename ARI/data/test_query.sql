SELECT 
    ps.position,
    s.title as song_title,
    s.artist_name,
    GROUP_CONCAT(CASE WHEN sc.credit_type = 'writer' THEN sw.name END) as writers,
    GROUP_CONCAT(CASE WHEN sc.credit_type = 'producer' THEN sw.name END) as producers,
    MAX(sc.source) as source
FROM playlist_songs ps
JOIN songs s ON ps.song_id = s.id
JOIN playlists p ON ps.playlist_id = p.id
LEFT JOIN song_credits sc ON s.id = sc.song_id
LEFT JOIN songwriters sw ON sc.songwriter_id = sw.id
WHERE p.name = 'NMF 5/30/25'
GROUP BY ps.position, s.id, s.title, s.artist_name
ORDER BY ps.position
LIMIT 5; 