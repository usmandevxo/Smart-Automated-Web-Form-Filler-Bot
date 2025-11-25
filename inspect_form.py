# -*- coding: utf-8 -*-
"""
Universal Form Inspector
Inspects any web form and extracts all input fields
"""

import json
import csv
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import Select
import time


class FormInspector:
    """Inspect any web form and extract field information"""
    
    def __init__(self, form_url):
        self.form_url = form_url
        self.driver = None
        
    def setup_driver(self):
        """Set up Chrome WebDriver"""
        chrome_options = Options()
        chrome_options.add_argument('--start-maximized')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        
        self.driver = webdriver.Chrome(options=chrome_options)
        print("[OK] Browser initialized")
        
    def inspect_form(self):
        """Inspect the form and extract all fields"""
        print(f"\n{'='*80}")
        print(f"INSPECTING FORM: {self.form_url}")
        print(f"{'='*80}\n")
        
        self.driver.get(self.form_url)
        time.sleep(3)  # Wait for form to load
        
        fields = []
        
        # Find all input fields
        print("Scanning for input fields...")
        input_elements = self.driver.find_elements(By.TAG_NAME, 'input')
        
        for element in input_elements:
            try:
                field_info = self._extract_field_info(element, 'input')
                if field_info and field_info['type'] not in ['hidden', 'submit', 'button']:
                    fields.append(field_info)
            except:
                continue
        
        # Find all textarea fields
        print("Scanning for textarea fields...")
        textarea_elements = self.driver.find_elements(By.TAG_NAME, 'textarea')
        
        for element in textarea_elements:
            try:
                field_info = self._extract_field_info(element, 'textarea')
                if field_info:
                    fields.append(field_info)
            except:
                continue
        
        # Find all select dropdowns
        print("Scanning for dropdown fields...")
        select_elements = self.driver.find_elements(By.TAG_NAME, 'select')
        
        for element in select_elements:
            try:
                field_info = self._extract_select_info(element)
                if field_info:
                    fields.append(field_info)
            except:
                continue
        
        # Find file upload fields
        print("Scanning for file upload fields...")
        file_elements = self.driver.find_elements(By.CSS_SELECTOR, 'input[type="file"]')
        
        for element in file_elements:
            try:
                field_info = self._extract_field_info(element, 'file')
                if field_info:
                    fields.append(field_info)
            except:
                continue
        
        print(f"\n[OK] Found {len(fields)} form fields\n")
        
        return fields
    
    def _extract_field_info(self, element, field_type):
        """Extract information about a field"""
        try:
            field_info = {
                'field_type': field_type,
                'type': element.get_attribute('type') or field_type,
                'name': element.get_attribute('name') or '',
                'id': element.get_attribute('id') or '',
                'placeholder': element.get_attribute('placeholder') or '',
                'class': element.get_attribute('class') or '',
                'required': element.get_attribute('required') is not None,
                'selector': ''
            }
            
            # Generate a selector
            if field_info['id']:
                field_info['selector'] = f"#{field_info['id']}"
            elif field_info['name']:
                field_info['selector'] = f"[name='{field_info['name']}']"
            else:
                field_info['selector'] = f".{field_info['class'].split()[0]}" if field_info['class'] else ''
            
            # Get label if available
            try:
                label = element.find_element(By.XPATH, ".//preceding::label[1]")
                field_info['label'] = label.text
            except:
                field_info['label'] = field_info['placeholder'] or field_info['name'] or field_info['id']
            
            return field_info
            
        except Exception as e:
            return None
    
    def _extract_select_info(self, element):
        """Extract information about a dropdown field"""
        try:
            select = Select(element)
            options = [opt.text for opt in select.options if opt.text.strip()]
            
            field_info = {
                'field_type': 'select',
                'type': 'dropdown',
                'name': element.get_attribute('name') or '',
                'id': element.get_attribute('id') or '',
                'class': element.get_attribute('class') or '',
                'required': element.get_attribute('required') is not None,
                'options': options,
                'selector': ''
            }
            
            # Generate a selector
            if field_info['id']:
                field_info['selector'] = f"#{field_info['id']}"
            elif field_info['name']:
                field_info['selector'] = f"[name='{field_info['name']}']"
            
            # Get label if available
            try:
                label = element.find_element(By.XPATH, ".//preceding::label[1]")
                field_info['label'] = label.text
            except:
                field_info['label'] = field_info['name'] or field_info['id']
            
            return field_info
            
        except Exception as e:
            return None
    
    def get_csv_columns(self, csv_path):
        """Get all column names from CSV"""
        try:
            with open(csv_path, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                columns = reader.fieldnames
                print(f"\n[OK] Found {len(columns)} columns in CSV")
                return list(columns)
        except Exception as e:
            print(f"[ERROR] Error reading CSV: {e}")
            return []
    
    def generate_mapping_template(self, fields, csv_columns, output_file='field_mapping.json'):
        """Generate a mapping template file"""
        mapping = {
            "form_url": self.form_url,
            "description": "Field mapping configuration - Map CSV columns to form fields",
            "instructions": [
                "For each form field, specify which CSV column to use",
                "Set 'csv_column' to the exact column name from your CSV",
                "Set 'enabled' to true to use this field, false to skip",
                "For dropdowns, you can add 'value_mapping' if CSV values differ from dropdown options"
            ],
            "csv_columns_available": csv_columns,
            "field_mappings": []
        }
        
        for field in fields:
            field_mapping = {
                "field_label": field.get('label', ''),
                "field_name": field.get('name', ''),
                "field_id": field.get('id', ''),
                "field_type": field.get('type', ''),
                "selector": field.get('selector', ''),
                "required": field.get('required', False),
                "enabled": False,  # User needs to enable
                "csv_column": "",  # User needs to set this
            }
            
            # Add dropdown options if available
            if 'options' in field:
                field_mapping['dropdown_options'] = field['options']
                field_mapping['value_mapping'] = {}
            
            mapping['field_mappings'].append(field_mapping)
        
        # Save to JSON file
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(mapping, f, indent=2, ensure_ascii=False)
        
        print(f"\n[OK] Mapping template saved to: {output_file}")
        print(f"\nNext steps:")
        print(f"1. Open '{output_file}' in a text editor")
        print(f"2. For each field you want to fill:")
        print(f"   - Set 'enabled': true")
        print(f"   - Set 'csv_column': to the matching column name")
        print(f"3. Save the file")
        print(f"4. Run the form filler script")
        
        return output_file
    
    def close(self):
        """Close the browser"""
        if self.driver:
            self.driver.quit()
            print("\n[OK] Browser closed")


def main():
    """Main function"""
    print("="*80)
    print("  UNIVERSAL FORM INSPECTOR")
    print("="*80)
    print("\nThis tool will:")
    print("1. Inspect any web form and detect all input fields")
    print("2. Read your CSV file to see available data columns")
    print("3. Generate a mapping file for easy configuration")
    print("="*80)
    
    # Get form URL
    form_url = input("\nEnter the form URL: ").strip()
    
    if not form_url:
        print("[WARN] No URL provided. Using example form...")
        form_url = "https://example.com/form"
    
    # Get CSV file
    csv_file = input("Enter CSV file path (default: emails.csv): ").strip()
    if not csv_file:
        csv_file = "emails.csv"
    
    # Get output mapping file
    output_file = input("Enter output mapping file name (default: field_mapping.json): ").strip()
    if not output_file:
        output_file = "field_mapping.json"
    
    # Create inspector
    inspector = FormInspector(form_url)
    
    try:
        # Setup browser
        inspector.setup_driver()
        
        # Inspect form
        fields = inspector.inspect_form()
        
        # Get CSV columns
        csv_columns = inspector.get_csv_columns(csv_file)
        
        # Generate mapping template
        if fields and csv_columns:
            inspector.generate_mapping_template(fields, csv_columns, output_file)
            
            print("\n" + "="*80)
            print("INSPECTION COMPLETE!")
            print("="*80)
        else:
            print("\n[ERROR] Failed to generate mapping template")
        
    except Exception as e:
        print(f"\n[ERROR] Error: {e}")
    
    finally:
        # Close browser
        input("\nPress Enter to close the browser...")
        inspector.close()


if __name__ == "__main__":
    main()
