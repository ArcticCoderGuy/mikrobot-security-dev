#!/usr/bin/env python
"""
Create required Kafka topics for MikroBot system
Based on Microbot-skeema.md specification
"""

from confluent_kafka.admin import AdminClient, NewTopic
import time

def create_topics():
    """Create all required Kafka topics"""
    
    # Kafka admin client
    admin = AdminClient({'bootstrap.servers': 'localhost:9092'})
    
    # Required topics from Microbot-skeema.md
    topics_to_create = [
        NewTopic("mikrobot.signals.raw", num_partitions=1, replication_factor=1),
        NewTopic("mikrobot.signals.execute", num_partitions=1, replication_factor=1),
        NewTopic("mikrobot.signals.analyze", num_partitions=1, replication_factor=1),
        NewTopic("mikrobot.signals.queue", num_partitions=1, replication_factor=1),
        NewTopic("mikrobot.signals.rejected", num_partitions=1, replication_factor=1)
    ]
    
    print("Creating Kafka topics for MikroBot...")
    
    # Create topics
    fs = admin.create_topics(topics_to_create)
    
    # Wait for operation to finish
    for topic, f in fs.items():
        try:
            f.result()  # The result itself is None
            print(f"OK Topic '{topic}' created successfully")
        except Exception as e:
            if "already exists" in str(e).lower():
                print(f"OK Topic '{topic}' already exists")
            else:
                print(f"ERROR Failed to create topic '{topic}': {e}")
    
    # List all topics to verify
    print("\nVerifying topics...")
    metadata = admin.list_topics(timeout=10)
    mikrobot_topics = [topic for topic in metadata.topics.keys() if 'mikrobot' in topic]
    
    print(f"\nMikroBot topics found ({len(mikrobot_topics)}):")
    for topic in sorted(mikrobot_topics):
        print(f"  - {topic}")
    
    if len(mikrobot_topics) >= 5:
        print("\nOK ALL TOPICS READY - MikroBot pipeline can start!")
    else:
        print(f"\nWARNING Only {len(mikrobot_topics)}/5 topics found - some may be missing")

if __name__ == '__main__':
    try:
        create_topics()
    except Exception as e:
        print(f"Error creating topics: {e}")
        print("Make sure Kafka is running on localhost:9092")