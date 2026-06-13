#!/usr/bin/env python3
"""
Day 6 — Task 5: Performance test that uploads 20 resumes to POST /api/v1/upload and measures total wall-clock time against the 120s NFR.
"""
import os
import time
import httpx
from pathlib import Path

def run_performance_test(resume_dir="sample_resumes", base_url="http://localhost:8000"):
    # Find all resume files in the directory
    resume_files = list(Path(resume_dir).glob("*.pdf"))
    if len(resume_files) < 20:
        print(f"Warning: Found only {len(resume_files)} resume files in {resume_dir}/. Generating 20 samples first...")
        import sys
        sys.path.insert(0, str(Path(__file__).parent.parent))
        from scripts.gen_sample_resumes import generate_sample_resumes
        generate_sample_resumes(resume_dir)
        resume_files = list(Path(resume_dir).glob("*.pdf"))
    
    # Prepare files for upload (limit to 20)
    files_to_upload = resume_files[:20]
    
    print(f"\nStarting performance test with {len(files_to_upload)} resumes...")
    print(f"Base URL: {base_url}")
    print(f"NFR requirement: Total time < 120 seconds\n")
    
    start_time = time.time()
    
    # Upload files using httpx
    files = []
    try:
        for i, file_path in enumerate(files_to_upload):
            files.append(("files", (file_path.name, open(file_path, "rb"), "application/pdf")))
        
        response = httpx.post(f"{base_url}/api/v1/upload", files=files, timeout=300)
        response.raise_for_status()
        result = response.json()
        
        total_time = time.time() - start_time
        
        # Print per-file results as a table
        print("-" * 100)
        print(f"{'Filename':<20} | {'Status':<10} | {'Candidate ID':<12} | {'AI Analysis':<12} | {'Time (ms)':<10}")
        print("-" * 100)
        for accepted in result.get("accepted", []):
            ai_status = "Yes" if accepted.get("ai_analysis") else "No"
            print(f"{accepted['saved_as']:<20} | {accepted['status']:<10} | {accepted['candidate_id']:<12} | {ai_status:<12} | {accepted['processing_time_ms']:<10}")
        
        for rejected in result.get("rejected", []):
            print(f"{rejected['filename']:<20} | {'Rejected':<10} | {'N/A':<12} | {'N/A':<12} | {'N/A':<10}")
        
        print("-" * 100)
        
        # Print batch summary
        batch_summary = result.get("batch_summary", {})
        print(f"\nBatch Summary:")
        print(f"  Total files: {batch_summary.get('total_files')}")
        print(f"  Accepted: {batch_summary.get('accepted_count')}")
        print(f"  Rejected: {batch_summary.get('rejected_count')}")
        print(f"  Duplicates: {batch_summary.get('duplicates_count')}")
        print(f"  AI analysis success: {batch_summary.get('ai_analysis_success')}")
        print(f"  AI analysis skipped: {batch_summary.get('ai_analysis_skipped')}")
        
        print(f"\nTotal wall-clock time: {total_time:.2f} seconds")
        
        # Check NFR
        if total_time < 120:
            print("\n✅ PASS: Performance test passed! Total time is under 120 seconds.")
            return True
        else:
            print("\n❌ FAIL: Performance test failed! Total time exceeds 120 seconds.")
            print("\nOptimization tips:")
            print("1. Run Gemini AI analysis concurrently using asyncio.gather or thread pools.")
            print("2. Process file uploads in parallel instead of sequentially.")
            return False
            
    except Exception as e:
        print(f"\nError during performance test: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        # Close all file handles
        for _, (_, f, _) in files:
            f.close()

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="RecruitFlow performance test")
    parser.add_argument("--resume-dir", default="sample_resumes", help="Directory with sample resumes")
    parser.add_argument("--base-url", default="http://localhost:8000", help="Base URL of the API server")
    args = parser.parse_args()
    
    success = run_performance_test(resume_dir=args.resume_dir, base_url=args.base_url)
    exit(0 if success else 1)
