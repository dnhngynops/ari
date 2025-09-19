#!/usr/bin/env python3
"""
ML Text Organizer for Producer Data Points
==========================================

This system organizes all extracted text data into ML-ready formats for training
models to identify specific data points like:
- Real names
- Publishers 
- Managers
- Record labels
- Social media handles
- Birth dates
- Locations

Text Organization:
1. Structured by data point type
2. Labeled examples for supervised learning
3. Context windows around target information
4. Feature extraction (word embeddings, patterns)
"""

import sqlite3
import json
import pandas as pd
import re
from typing import Dict, List, Optional, Tuple
from datetime import datetime
from collections import defaultdict
import hashlib
import os

class MLTextOrganizer:
    """Organize producer text data for ML training"""
    
    def __init__(self, db_path: str = "data/music_industry_production.db"):
        self.db_path = db_path
        
        # Known data point patterns for labeled training data
        self.known_patterns = {
            'real_name': [
                ('Metro Boomin', 'Leland Tyler Wayne'),
                ('Charlie Handsome', 'Ryan Vojtesak'),
                ('Dr. Dre', 'Andre Romelle Young'),
                ('Timbaland', 'Timothy Zachary Mosley'),
                ('Pharrell Williams', 'Pharrell Lanscilo Williams')
            ],
            'publishers': [
                ('Metro Boomin', 'Boominati Publishing'),
                ('Charlie Handsome', 'ASCAP'),
                ('Dr. Dre', 'Aftermath Publishing')
            ],
            'instagram_handles': [
                ('Metro Boomin', '@metro_boomin'),
                ('Charlie Handsome', '@charliehandsome')
            ]
        }
    
    def extract_ml_training_data(self, producer_name: str) -> Dict:
        """Extract and organize all text data for a producer for ML training"""
        
        training_data = {
            'producer_name': producer_name,
            'text_sources': [],
            'labeled_examples': [],
            'context_windows': [],
            'features': {},
            'extraction_metadata': {
                'extracted_at': datetime.now().isoformat(),
                'total_text_length': 0,
                'source_count': 0
            }
        }
        
        # 1. Get all raw text for this producer
        raw_texts = self._get_producer_raw_texts(producer_name)
        training_data['text_sources'] = raw_texts
        training_data['extraction_metadata']['source_count'] = len(raw_texts)
        training_data['extraction_metadata']['total_text_length'] = sum(len(text['full_text']) for text in raw_texts)
        
        # 1b. Get Google AI summaries (high-value structured data)
        ai_summaries = self._get_producer_ai_summaries(producer_name)
        training_data['ai_summaries'] = ai_summaries
        training_data['extraction_metadata']['ai_summaries_count'] = len(ai_summaries)
        
        # 2. Create labeled examples using known patterns
        training_data['labeled_examples'] = self._create_labeled_examples(producer_name, raw_texts)
        
        # 3. Extract context windows around potential data points (includes AI summaries)
        all_text_sources = raw_texts + [{'full_text': ai['summary_text'], 'url': 'ai_summary', 'source_type': 'ai_summary', **ai} for ai in ai_summaries]
        training_data['context_windows'] = self._extract_context_windows(producer_name, all_text_sources)
        
        # 4. Generate ML features
        training_data['features'] = self._generate_ml_features(raw_texts)
        
        return training_data
    
    def _get_producer_raw_texts(self, producer_name: str) -> List[Dict]:
        """Get all raw text content for a producer from database"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT 
                    prc.url,
                    prc.source_type,
                    prc.page_title,
                    prc.cleaned_text as full_text,
                    prc.meta_description,
                    prc.page_meta,
                    prc.content_length,
                    pu.url_category,
                    pu.title as search_title,
                    pu.snippet as search_snippet,
                    pu.confidence_score
                FROM producer_raw_content prc
                LEFT JOIN producer_urls pu ON prc.url = pu.url
                WHERE prc.producer_name = ?
                ORDER BY prc.content_length DESC
            """, (producer_name,))
            
            raw_texts = []
            for row in cursor.fetchall():
                text_data = dict(row)
                
                # Parse metadata
                try:
                    text_data['metadata'] = json.loads(row['page_meta']) if row['page_meta'] else {}
                except:
                    text_data['metadata'] = {}
                
                raw_texts.append(text_data)
            
            return raw_texts
    
    def _get_producer_ai_summaries(self, producer_name: str) -> List[Dict]:
        """Get all Google AI summaries for a producer"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT 
                    summary_text,
                    source_query,
                    quality_score,
                    summary_metadata,
                    capture_date
                FROM producer_ai_summaries
                WHERE producer_name = ?
                ORDER BY quality_score DESC, capture_date DESC
            """, (producer_name,))
            
            ai_summaries = []
            for row in cursor.fetchall():
                summary_data = dict(row)
                
                # Parse metadata
                try:
                    summary_data['metadata'] = json.loads(row['summary_metadata']) if row['summary_metadata'] else {}
                except:
                    summary_data['metadata'] = {}
                
                ai_summaries.append(summary_data)
            
            return ai_summaries
    
    def _create_labeled_examples(self, producer_name: str, raw_texts: List[Dict]) -> List[Dict]:
        """Create labeled training examples using known data points"""
        labeled_examples = []
        
        # Check if we have known data for this producer
        for data_type, known_data in self.known_patterns.items():
            producer_data = [item for item in known_data if item[0] == producer_name]
            
            if producer_data:
                known_value = producer_data[0][1]
                
                # Find this value in the raw text
                for text_source in raw_texts:
                    text = text_source['full_text']
                    
                    # Look for exact matches and variations
                    patterns_to_find = [
                        known_value,
                        known_value.replace('.', ''),  # Remove periods
                        known_value.replace(',', ''),  # Remove commas
                        known_value.lower(),
                        known_value.upper()
                    ]
                    
                    for pattern in patterns_to_find:
                        if pattern in text:
                            # Extract context around the match
                            match_start = text.find(pattern)
                            context_start = max(0, match_start - 200)
                            context_end = min(len(text), match_start + len(pattern) + 200)
                            context = text[context_start:context_end]
                            
                            labeled_examples.append({
                                'data_type': data_type,
                                'producer_name': producer_name,
                                'target_value': known_value,
                                'found_pattern': pattern,
                                'context': context,
                                'source_url': text_source['url'],
                                'source_type': text_source['source_type'],
                                'match_position': match_start,
                                'confidence': 1.0,  # Known correct examples
                                'label': 'positive'
                            })
                            break  # Only need one match per text source
        
        return labeled_examples
    
    def _extract_context_windows(self, producer_name: str, raw_texts: List[Dict]) -> List[Dict]:
        """Extract context windows around potential data points"""
        context_windows = []
        
        # Define patterns that might indicate data points
        data_point_indicators = {
            'real_name': [
                r'(?:real name|birth name|born|born as|whose name is|named)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)',
                r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)(?:\s*,?\s*(?:better known|known professionally|known simply)\s+as)',
                r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)\s*\([^)]*born[^)]*\)'
            ],
            'publisher': [
                r'(?:published by|publishing|publisher|published through)\s+([A-Z][A-Za-z\s&]+(?:Publishing|Music))',
                r'([A-Z][A-Za-z\s&]+(?:Publishing|Music))\s+(?:published|represents|publishes)',
                r'signed to\s+([A-Z][A-Za-z\s&]+(?:Publishing|Music))'
            ],
            'instagram_handle': [
                r'@([a-zA-Z0-9_.]+)',
                r'instagram\.com/([a-zA-Z0-9_.]+)',
                r'IG:\s*@?([a-zA-Z0-9_.]+)'
            ],
            'manager': [
                r'(?:managed by|manager|management)\s+([A-Z][A-Za-z\s&]+(?:Management|Entertainment))',
                r'([A-Z][A-Za-z\s&]+(?:Management|Entertainment))\s+(?:manages|represents)'
            ],
            'record_label': [
                r'(?:signed to|record label|label)\s+([A-Z][A-Za-z\s&]+(?:Records|Music|Entertainment))',
                r'([A-Z][A-Za-z\s&]+(?:Records|Music))\s+(?:artist|signed)'
            ]
        }
        
        for text_source in raw_texts:
            text = text_source['full_text']
            
            for data_type, patterns in data_point_indicators.items():
                for pattern in patterns:
                    for match in re.finditer(pattern, text, re.IGNORECASE):
                        if match.group(1):  # Ensure we captured a group
                            extracted_value = match.group(1).strip()
                            
                            # Extract broader context
                            match_start = match.start()
                            context_start = max(0, match_start - 300)
                            context_end = min(len(text), match.end() + 300)
                            context = text[context_start:context_end]
                            
                            context_windows.append({
                                'data_type': data_type,
                                'producer_name': producer_name,
                                'extracted_value': extracted_value,
                                'pattern_used': pattern,
                                'context': context,
                                'source_url': text_source['url'],
                                'source_type': text_source['source_type'],
                                'match_position': match_start,
                                'confidence': 0.7,  # Pattern-based extraction
                                'label': 'candidate'  # Needs verification
                            })
        
        return context_windows
    
    def _generate_ml_features(self, raw_texts: List[Dict]) -> Dict:
        """Generate ML features from raw text"""
        features = {
            'text_statistics': {},
            'source_diversity': {},
            'content_indicators': {},
            'structural_features': {}
        }
        
        # Text statistics
        total_chars = sum(len(text['full_text']) for text in raw_texts)
        total_words = sum(len(text['full_text'].split()) for text in raw_texts)
        
        features['text_statistics'] = {
            'total_character_count': total_chars,
            'total_word_count': total_words,
            'average_text_length': total_chars / len(raw_texts) if raw_texts else 0,
            'source_count': len(raw_texts)
        }
        
        # Source diversity
        source_types = [text['source_type'] for text in raw_texts]
        features['source_diversity'] = {
            'unique_source_types': list(set(source_types)),
            'wikipedia_present': 'wikipedia' in source_types,
            'social_media_present': 'social_media' in source_types,
            'music_platform_present': 'music_platform' in source_types
        }
        
        # Content indicators (keywords that suggest data points)
        all_text = ' '.join(text['full_text'] for text in raw_texts).lower()
        
        features['content_indicators'] = {
            'contains_real_name_keywords': any(keyword in all_text for keyword in ['real name', 'born as', 'birth name']),
            'contains_publisher_keywords': any(keyword in all_text for keyword in ['publisher', 'publishing', 'published by']),
            'contains_social_keywords': any(keyword in all_text for keyword in ['instagram', 'twitter', '@']),
            'contains_biographical_keywords': any(keyword in all_text for keyword in ['born', 'age', 'early life', 'biography'])
        }
        
        return features
    
    def export_ml_training_dataset(self, producer_list: List[str] = None, output_file: str = None) -> str:
        """Export complete ML training dataset for multiple producers"""
        if producer_list is None:
            # Get all producers with text data
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT DISTINCT producer_name 
                    FROM producer_raw_content 
                    ORDER BY producer_name
                """)
                producer_list = [row[0] for row in cursor.fetchall()]
        
        # Collect training data for all producers
        complete_dataset = {
            'dataset_metadata': {
                'created_at': datetime.now().isoformat(),
                'producer_count': len(producer_list),
                'version': '1.0'
            },
            'producers': {}
        }
        
        for producer_name in producer_list:
            print(f"📊 Processing {producer_name} for ML dataset...")
            producer_data = self.extract_ml_training_data(producer_name)
            complete_dataset['producers'][producer_name] = producer_data
        
        # Export to JSON file
        if output_file is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = f"phase4/data/ml_training_dataset_{timestamp}.json"
        
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(complete_dataset, f, indent=2, ensure_ascii=False)
        
        print(f"📁 ML training dataset exported to: {output_file}")
        return output_file
    
    def generate_training_summary(self, dataset_file: str) -> Dict:
        """Generate summary statistics for ML training dataset"""
        with open(dataset_file, 'r', encoding='utf-8') as f:
            dataset = json.load(f)
        
        summary = {
            'dataset_overview': {
                'total_producers': len(dataset['producers']),
                'creation_date': dataset['dataset_metadata']['created_at']
            },
            'data_point_distribution': defaultdict(int),
            'source_type_distribution': defaultdict(int),
            'text_statistics': {
                'total_text_sources': 0,
                'total_labeled_examples': 0,
                'total_context_windows': 0,
                'average_text_per_producer': 0
            }
        }
        
        total_text_length = 0
        for producer_name, producer_data in dataset['producers'].items():
            # Count data point types
            for example in producer_data['labeled_examples']:
                summary['data_point_distribution'][example['data_type']] += 1
            
            for window in producer_data['context_windows']:
                summary['data_point_distribution'][f"{window['data_type']}_candidate"] += 1
            
            # Count source types
            for source in producer_data['text_sources']:
                summary['source_type_distribution'][source['source_type']] += 1
            
            # Text statistics
            summary['text_statistics']['total_text_sources'] += len(producer_data['text_sources'])
            summary['text_statistics']['total_labeled_examples'] += len(producer_data['labeled_examples'])
            summary['text_statistics']['total_context_windows'] += len(producer_data['context_windows'])
            total_text_length += producer_data['extraction_metadata']['total_text_length']
        
        summary['text_statistics']['average_text_per_producer'] = total_text_length / len(dataset['producers'])
        
        return dict(summary)

# Example usage and testing
if __name__ == "__main__":
    organizer = MLTextOrganizer()
    
    # Test with a single producer
    print("🧠 Testing ML text organization...")
    test_data = organizer.extract_ml_training_data("Metro Boomin")
    print(f"Extracted data for Metro Boomin:")
    print(f"  Text sources: {len(test_data['text_sources'])}")
    print(f"  Labeled examples: {len(test_data['labeled_examples'])}")
    print(f"  Context windows: {len(test_data['context_windows'])}")
    
    # Export small test dataset
    # dataset_file = organizer.export_ml_training_dataset(["Metro Boomin", "Charlie Handsome"])
    # summary = organizer.generate_training_summary(dataset_file)
    # print(f"Dataset summary: {summary}") 