from sqlalchemy.orm import Session
from typing import Tuple, Dict, List
import uuid

from ingest.loader import get_files_from_folder
from ingest.extractor import extract_text
from ingest.chunker import chunk_text
from ingest.embedder import create_embeddings_batch
from db.models import Document


def should_process_file(db: Session, file_path: str, file_hash: str) -> Tuple[bool, str]:
    """
    Check if file needs processing based on hash
    """
    existing = db.query(Document).filter(Document.file_path == file_path).first()
    
    if not existing:
        return True, "new"
    elif existing.file_hash != file_hash:
        return True, "modified"
    else:
        return False, "unchanged"


def delete_file_chunks(db: Session, file_path: str):
    """
    Delete all chunks for a specific file
    """
    db.query(Document).filter(Document.file_path == file_path).delete()
    db.commit()


def ingest_file(db: Session, file_info: Dict):
    """
    Ingest a single file: extract, chunk, embed, store
    """
    file_path = file_info['path']
    file_hash = file_info['hash']
    
    # Check if processing needed
    should_process, reason = should_process_file(db, file_path, file_hash)
    
    if not should_process:
        print(f"Skipping {file_info['name']} (unchanged)")
        return
    
    print(f"Processing {file_info['name']} ({reason})")
    
    # If modified, delete old chunks
    if reason == "modified":
        delete_file_chunks(db, file_path)
    
    try:
        # Extract text
        text = extract_text(file_path)
        
        if not text or not text.strip():
            print(f"No text content found in {file_info['name']}")
            return
        
        # Chunk text
        chunks = chunk_text(text)
        
        if not chunks:
            print(f"No chunks extracted from {file_info['name']}")
            return
        
        print(f"Created {len(chunks)} chunks")
        
        # Create embeddings (batch)
        print(f"Generating embeddings...")
        embeddings = create_embeddings_batch(chunks)
        
        # Store in database
        print(f"Storing in database...")
        for chunk, embedding in zip(chunks, embeddings):
            doc = Document(
                id=uuid.uuid4(),
                file_path=file_path,
                chunk_text=chunk,
                embedding=embedding,
                file_hash=file_hash,
                doc_metadata={'file_name': file_info['name'], 'extension': file_info['extension']}
            )
            db.add(doc)
        
        db.commit()
        print(f"Successfully ingested {len(chunks)} chunks from {file_info['name']}")
        
    except Exception as e:
        print(f"Error processing {file_info['name']}: {str(e)}")
        db.rollback()
        raise


def cleanup_deleted_files(db: Session, current_files: List[Dict]):
    """
    Remove documents from database that no longer exist in the folder
    
    Args:
        db: Database session
        current_files: List of current files from folder
    """
    # Get all unique file paths from current files
    current_file_paths = {f['path'] for f in current_files}
    
    # Get all file paths from database
    db_file_paths = db.query(Document.file_path).distinct().all()
    db_file_paths = {row[0] for row in db_file_paths}
    
    # Find files in DB but not in folder (deleted files)
    deleted_files = db_file_paths - current_file_paths
    
    if deleted_files:
        print(f"🗑️  Cleaning up deleted files:\n")
        for file_path in deleted_files:
            file_name = file_path.split('/')[-1]
            deleted_count = db.query(Document).filter(Document.file_path == file_path).delete()
            db.commit()
            print(f"  ❌ Removed {file_name} ({deleted_count} chunks)")
        print()


def ingest_all(db: Session, docs_folder: str = "./docs"):
    """
    Ingest all files from docs folder
    Also removes documents that were deleted from the folder
    """
    print(f"\n{'='*60}")
    print(f"Starting document ingestion from: {docs_folder}")
    print(f"{'='*60}\n")
    
    files = get_files_from_folder(docs_folder)
    
    # Clean up deleted files first
    cleanup_deleted_files(db, files)
    
    if not files:
        print("No files found in docs folder")
        print(f"Supported formats: PDF, DOCX, TXT, MD")
        return
    
    print(f"Found {len(files)} files\n")
    
    success_count = 0
    skip_count = 0
    error_count = 0
    
    for file_info in files:
        try:
            _, reason = should_process_file(db, file_info['path'], file_info['hash'])
            
            if reason == "unchanged":
                skip_count += 1
            
            ingest_file(db, file_info)
            
            if reason != "unchanged":
                success_count += 1
                
        except Exception as e:
            error_count += 1
            print(f"Error processing {file_info['name']}: {str(e)}")
    
    print(f"\n{'='*60}")
    print(f"Ingestion Summary:")
    print(f"Successfully processed: {success_count}")
    print(f"Skipped (unchanged): {skip_count}")
    print(f"Errors: {error_count}")
    print(f"{'='*60}\n")

