"""
OSNA Final Project - Main Execution Script
Runs all analysis scripts in the correct order.

Execution Order:
1. Generate block group to community area crosswalk
2. Load and prepare citywide data
3. Network analysis (citywide)
4. Geographic mapping
5. Alternative clustering analysis
6. Temporal analysis (2010 vs 2020)
7. Generate final report

Usage:
    python main.py              # Run all scripts
    python main.py --skip-crosswalk  # Skip crosswalk generation (if already exists)
"""

import subprocess
import sys
from pathlib import Path
from datetime import datetime
import argparse

# Project paths
project_root = Path(__file__).resolve().parent
code_dir = project_root / 'code'

# Define all scripts in execution order
SCRIPTS = [
    ('00_create_blockgroup_ca_crosswalk.py', 'Generate Block Group to CA Crosswalk'),
    ('01_load_and_prep_citywide_data.py', 'Load and Prepare Citywide Data'),
    ('02_network_analysis_citywide.py', 'Network Analysis (Citywide)'),
    ('03_geographic_mapping.py', 'Geographic Mapping'),
    ('04_alternative_clustering.py', 'Alternative Clustering Analysis'),
    ('05_temporal_analysis.py', 'Temporal Analysis (2010 vs 2020)'),
    ('06_generate_final_report.py', 'Generate Final Report')
]

def print_header(title):
    """Print formatted header."""
    print("\n" + "="*80)
    print(title.center(80))
    print("="*80 + "\n")

def run_script(script_path, description):
    """Run a single Python script and return success status."""
    print_header(f"Running: {description}")
    print(f"Script: {script_path.name}")
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    try:
        result = subprocess.run(
            [sys.executable, str(script_path)],
            cwd=project_root,
            capture_output=False,
            text=True,
            check=True
        )
        print(f"\n✓ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"\n✗ {description} failed with error code {e.returncode}")
        return False
    except KeyboardInterrupt:
        print(f"\n✗ {description} interrupted by user")
        return False
    except Exception as e:
        print(f"\n✗ {description} failed with error: {str(e)}")
        return False

def main():
    """Main execution function."""
    parser = argparse.ArgumentParser(description='Run OSNA Final Project analysis pipeline')
    parser.add_argument('--skip-crosswalk', action='store_true',
                       help='Skip crosswalk generation (use existing crosswalk)')
    parser.add_argument('--start-from', type=int, choices=range(0, 7), metavar='N',
                       help='Start from script N (0-6)')
    parser.add_argument('--only', type=int, choices=range(0, 7), metavar='N',
                       help='Run only script N (0-6)')
    args = parser.parse_args()
    
    print_header("OSNA Final Project - Complete Analysis Pipeline")
    print(f"Start Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Project Root: {project_root}")
    print(f"Python: {sys.executable}")
    
    # Determine which scripts to run
    scripts_to_run = SCRIPTS.copy()
    
    if args.skip_crosswalk:
        print("\nNote: Skipping crosswalk generation (--skip-crosswalk flag set)")
        scripts_to_run = scripts_to_run[1:]
    
    if args.only is not None:
        print(f"\nNote: Running only script {args.only}")
        scripts_to_run = [SCRIPTS[args.only]]
    elif args.start_from is not None:
        print(f"\nNote: Starting from script {args.start_from}")
        scripts_to_run = SCRIPTS[args.start_from:]
    
    # Run all scripts
    results = []
    start_time = datetime.now()
    
    for i, (script_name, description) in enumerate(scripts_to_run):
        script_path = code_dir / script_name
        
        if not script_path.exists():
            print(f"\n✗ Warning: Script not found: {script_path}")
            results.append((script_name, description, False))
            continue
        
        success = run_script(script_path, description)
        results.append((script_name, description, success))
        
        # Stop if script failed
        if not success:
            print(f"\n✗ Pipeline stopped due to failure in: {description}")
            break
    
    # Print summary
    end_time = datetime.now()
    duration = end_time - start_time
    
    print_header("PIPELINE EXECUTION SUMMARY")
    print(f"Total Duration: {duration}")
    print(f"Scripts Run: {len(results)}/{len(scripts_to_run)}\n")
    
    print("Results:")
    for script_name, description, success in results:
        status = "✓ PASS" if success else "✗ FAIL"
        print(f"  {status}  {description}")
    
    # Exit code
    if all(result[2] for result in results):
        print("\n" + "="*80)
        print("ALL SCRIPTS COMPLETED SUCCESSFULLY!".center(80))
        print("="*80 + "\n")
        return 0
    else:
        print("\n" + "="*80)
        print("PIPELINE COMPLETED WITH ERRORS".center(80))
        print("="*80 + "\n")
        return 1

if __name__ == '__main__':
    sys.exit(main())
