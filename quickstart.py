# -*- coding: utf-8 -*-
"""
Quick setup script for universal form automation
"""

from inspect_form import FormInspector

# Configure these settings
# FORM_URL = "https://forms.zohopublic.com/..." 
CSV_FILE = "data_sample.csv"
OUTPUT_FILE = "field_mapping.json"

def main():
    print("="*80)
    print("  QUICK SETUP - Universal Form Automation")
    print("="*80)
    
    # Get form URL from user
    form_url = input("\nEnter the form URL to inspect: ").strip()
    if not form_url:
        print("[ERROR] URL is required!")
        return

    print(f"\nForm URL: {form_url}")
    print(f"CSV File: {CSV_FILE}")
    print(f"Output: {OUTPUT_FILE}")
    print("="*80)
    
    # Create inspector
    inspector = FormInspector(form_url)
    
    try:
        # Setup browser
        print("\nInitializing browser...")
        inspector.setup_driver()
        
        # Inspect form
        print("\nInspecting form...")
        fields = inspector.inspect_form()
        
        # Get CSV columns
        print(f"\nReading CSV: {CSV_FILE}...")
        csv_columns = inspector.get_csv_columns(CSV_FILE)
        
        # Generate mapping template
        if fields and csv_columns:
            print(f"\nGenerating mapping template...")
            inspector.generate_mapping_template(fields, csv_columns, OUTPUT_FILE)
            
            print("\n" + "="*80)
            print("SUCCESS! Mapping file generated")
            print("="*80)
            print(f"\nNext step: Edit '{OUTPUT_FILE}' to configure field mappings")
        else:
            print("\n[ERROR] Failed to generate mapping template")
        
    except Exception as e:
        print(f"\n[ERROR] Error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        # Close browser
        print("\nClosing browser...")
        inspector.close()
        print("\nDone!")


if __name__ == "__main__":
    main()
