# Reproducibility Package

## Environment
- **OS**: Windows 11 (10.0.26200)
- **Python**: 3.14.0 (tags/v3.14.0:ebf955d, Oct  7 2025, 10:15:03) [MSC v.1944 64 bit (AMD64)]
- **Working Directory**: ./mirage-replication

## Package Versions
```
pandas==3.0.1
scipy==N/A
scikit-learn==1.8.0
httpx==0.28.1
numpy==2.4.2
```

## Ollama Models
- **3B (Original)**: llama3.2
- **8B (Validation)**: llama3.1:8b
- **Endpoint**: http://localhost:11434/api/generate

## Database Schema
```sql
CREATE TABLE channels (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    youtube_id VARCHAR(64) UNIQUE NOT NULL,
    title VARCHAR(500) NOT NULL,
    description TEXT DEFAULT '',
    subscriber_count INTEGER DEFAULT 0,
    video_count INTEGER DEFAULT 0,
    category VARCHAR(50) DEFAULT 'other',
    trust_score FLOAT,
    created_at DATETIME, updated_at DATETIME
);

CREATE TABLE videos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    youtube_id VARCHAR(64) UNIQUE NOT NULL,
    channel_id INTEGER REFERENCES channels(id),
    title VARCHAR(500) NOT NULL,
    description TEXT DEFAULT '',
    duration_seconds INTEGER DEFAULT 0,
    view_count INTEGER DEFAULT 0,
    like_count INTEGER DEFAULT 0,
    published_at DATETIME,
    relevance_score FLOAT,
    created_at DATETIME
);

CREATE TABLE transcripts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    video_id INTEGER REFERENCES videos(id),
    language VARCHAR(10), source VARCHAR(50),
    raw_text TEXT, word_count INTEGER,
    created_at DATETIME
);

CREATE TABLE structured_contents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    transcript_id INTEGER REFERENCES transcripts(id),
    summary TEXT, key_points TEXT, topics TEXT,
    sentiment VARCHAR(20), confidence_score FLOAT,
    model_used VARCHAR(100), qa_pairs TEXT,
    entities TEXT, chunks TEXT, created_at DATETIME
);
```

## Pipeline Commands
```bash
# Stage 1: Discovery (already in DB)
# ytintel discover-bulk "AI agents" --curated --store

# Stage 2: Transcription (already in DB)
# Ran via youtube-transcript-api + whisper fallback

# Stage 3: HCI extraction via Ollama 3B
cd ./
source .venv/Scripts/activate
python hci_analysis.py

# Stage 4: Inferential analysis
python scripts/hci_inferential_analysis.py

# Stage 5: Validation pipeline
python scripts/validation_pipeline.py
```

## Random Seeds
- Sample selection (Task 1A): `random.seed(42)`, n=120
- Prompt sensitivity (Task 2): `random.seed(123)`, n=80
- Bootstrap (Task 4): `np.random.seed(42)`, B=10,000

## Runtime Estimates
- Stage 3 (584 x 3B): ~1.5 hours
- Task 1A (120 x 8B): ~30-60 minutes
- Task 1B (584 x 8B): ~3-4 hours
- Task 2 (240 x 8B): ~1-2 hours
- Tasks 3-5: <5 minutes (pure computation)
