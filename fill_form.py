# -*- coding: utf-8 -*-
"""
Universal Form Filler
Automatically fills any web form using field_mapping.json configuration
"""

import json
import csv
import os
import time
import logging
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('form_automation.log'),
        logging.StreamHandler()
    ]
)


class UniversalFormFiller:
    """Universal form filler that works with any web form"""
    
    def __init__(self, mapping_file='field_mapping.json', csv_file='data_sample.csv'):
        self.mapping_file = mapping_file
        self.csv_file = csv_file
        self.driver = None
        self.wait = None
        self.config = None
        
    def load_mapping(self):
        """Load field mapping configuration"""
        try:
            with open(self.mapping_file, 'r', encoding='utf-8') as f:
                self.config = json.load(f)
            
            logging.info(f"Loaded mapping from: {self.mapping_file}")
            logging.info(f"Form URL: {self.config.get('form_url', 'Not specified')}")
            
            # Count enabled mappings
            enabled_count = sum(1 for m in self.config.get('field_mappings', []) if m.get('enabled', False))
            logging.info(f"Enabled field mappings: {enabled_count}")
            
            return True
        except Exception as e:
            logging.error(f"Error loading mapping file: {e}")
            return False
    
    def setup_driver(self):
        """Set up Chrome WebDriver"""
        chrome_options = Options()
        chrome_options.add_argument('--start-maximized')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        self.driver = webdriver.Chrome(options=chrome_options)
        self.wait = WebDriverWait(self.driver, 15)
        logging.info("Chrome WebDriver initialized successfully")
    
    def read_csv(self):
        """Read CSV file and return list of dictionaries"""
        data_list = []
        try:
            with open(self.csv_file, 'r', encoding='utf-8') as file:
                csv_reader = csv.DictReader(file)
                for row in csv_reader:
                    data_list.append(row)
            logging.info(f"Successfully read {len(data_list)} records from CSV")
            return data_list
        except Exception as e:
            logging.error(f"Error reading CSV file: {e}")
            return []
    
    def find_element_by_mapping(self, mapping):
        """Find element using mapping configuration"""
        element = None
        
        # Try different selectors in order of preference
        try:
            # Try by ID
            if mapping.get('field_id'):
                try:
                    element = self.driver.find_element(By.ID, mapping['field_id'])
                    return element
                except:
                    pass
            
            # Try by name
            if mapping.get('field_name'):
                try:
                    element = self.driver.find_element(By.NAME, mapping['field_name'])
                    return element
                except:
                    pass
            
            # Try by selector
            if mapping.get('selector'):
                try:
                    element = self.driver.find_element(By.CSS_SELECTOR, mapping['selector'])
                    return element
                except:
                    pass
            
        except Exception as e:
            logging.debug(f"Error finding element: {e}")
        
        return element
    
    def fill_field(self, mapping, data):
        """Fill a single field based on mapping"""
        try:
            # Skip if not enabled
            if not mapping.get('enabled', False):
                return True
            
            # Get CSV column value
            csv_column = mapping.get('csv_column', '')
            if not csv_column or csv_column not in data:
                logging.warning(f"CSV column '{csv_column}' not found for field '{mapping.get('field_label')}'")
                return True
            
            value = data[csv_column]
            
            # Skip if no value
            if not value or not str(value).strip():
                logging.debug(f"No value for field '{mapping.get('field_label')}'")
                return True
            
            # Find the element
            element = self.find_element_by_mapping(mapping)
            
            if not element:
                logging.warning(f"Could not find element for field '{mapping.get('field_label')}'")
                return False
            
            # Fill based on field type
            field_type = mapping.get('field_type', '').lower()
            
            if field_type == 'select' or field_type == 'dropdown':
                # Handle dropdown
                select = Select(element)
                
                # Check if value mapping exists
                value_mapping = mapping.get('value_mapping', {})
                mapped_value = value_mapping.get(value, value)
                
                try:
                    # Try exact match
                    select.select_by_visible_text(mapped_value)
                    logging.debug(f"Selected '{mapped_value}' in '{mapping.get('field_label')}'")
                except:
                    try:
                        # Try by value
                        select.select_by_value(mapped_value)
                        logging.debug(f"Selected by value '{mapped_value}' in '{mapping.get('field_label')}'")
                    except:
                        # Try case-insensitive match
                        for option in select.options:
                            if option.text.lower() == mapped_value.lower():
                                select.select_by_visible_text(option.text)
                                logging.debug(f"Selected '{option.text}' in '{mapping.get('field_label')}'")
                                break
                
            elif field_type == 'file':
                # Handle file upload
                # Assume value is relative path to file
                attachments_folder = Path('attachments')
                filename = value.replace('attachments\\', '').replace('attachments/', '')
                file_path = attachments_folder / filename
                abs_path = os.path.abspath(str(file_path))
                
                if os.path.exists(abs_path):
                    element.send_keys(abs_path)
                    logging.info(f"Uploaded file: {filename}")
                    time.sleep(2)  # Wait for upload
                else:
                    logging.error(f"File not found: {abs_path}")
                    return False
            
            else:
                # Handle text input, textarea, etc.
                element.clear()
                element.send_keys(str(value))
                logging.debug(f"Filled '{mapping.get('field_label')}' with '{value}'")
            
            return True
            
        except Exception as e:
            logging.error(f"Error filling field '{mapping.get('field_label')}': {e}")
            return False
    
    def submit_form(self):
        """Submit the form"""
        try:
            # Try to find submit button
            submit_selectors = [
                "button[type='submit']",
                "input[type='submit']",
                "button.submit",
                "button.zfbtnSubmit",
                "//button[contains(text(), 'Submit')]",
                "//input[@value='Submit']"
            ]
            
            submit_button = None
            for selector in submit_selectors:
                try:
                    if selector.startswith('//'):
                        submit_button = self.driver.find_element(By.XPATH, selector)
                    else:
                        submit_button = self.driver.find_element(By.CSS_SELECTOR, selector)
                    
                    if submit_button and submit_button.is_displayed():
                        break
                except:
                    continue
            
            if submit_button:
                logging.info("Submitting form...")
                submit_button.click()
                time.sleep(3)
                logging.info("[SUCCESS] Form submitted")
                return True
            else:
                logging.warning("Submit button not found")
                return False
                
        except Exception as e:
            logging.error(f"Error submitting form: {e}")
            return False
    
    def fill_single_form(self, data):
        """Fill form with data from a single CSV row"""
        try:
            # Navigate to form
            form_url = self.config.get('form_url', '')
            if not form_url:
                logging.error("No form URL specified in mapping")
                return False
            
            self.driver.get(form_url)
            time.sleep(3)  # Wait for form to load
            
            # Fill all enabled fields
            success = True
            for mapping in self.config.get('field_mappings', []):
                if mapping.get('enabled', False):
                    if not self.fill_field(mapping, data):
                        success = False
                    time.sleep(0.3)  # Small delay between fields
            
            # Submit form
            if success:
                self.submit_form()
                time.sleep(2)
            
            return success
            
        except Exception as e:
            logging.error(f"Error filling form: {e}")
            return False
    
    def process_all_records(self, start_index=0, end_index=None):
        """Process all records from CSV"""
        data_list = self.read_csv()
        
        if not data_list:
            logging.error("No data to process")
            return
        
        if end_index is None:
            end_index = len(data_list)
        
        self.setup_driver()
        
        success_count = 0
        fail_count = 0
        
        try:
            for index in range(start_index, min(end_index, len(data_list))):
                data = data_list[index]
                logging.info(f"\n{'='*80}")
                logging.info(f"Processing record {index + 1}/{len(data_list)}")
                
                # Try to get name or email for logging
                name = f"{data.get('FirstName', '')} {data.get('LastName', '')}".strip()
                if not name:
                    name = data.get('Email', f'Record {index + 1}')
                logging.info(f"Record: {name}")
                logging.info(f"{'='*80}")
                
                if self.fill_single_form(data):
                    success_count += 1
                    logging.info(f"[OK] Successfully processed record {index + 1}")
                else:
                    fail_count += 1
                    logging.error(f"[FAIL] Failed to process record {index + 1}")
                
                # Delay between submissions
                time.sleep(3)
        
        finally:
            if self.driver:
                self.driver.quit()
                logging.info("Browser closed")
        
        logging.info(f"\n{'='*80}")
        logging.info(f"Processing complete!")
        logging.info(f"Success: {success_count}, Failed: {fail_count}")
        logging.info(f"{'='*80}")
    
    def test_single_record(self, record_index=0):
        """Test with a single record for debugging"""
        logging.info("Running in TEST MODE - processing single record")
        self.process_all_records(start_index=record_index, end_index=record_index + 1)


def main():
    """Main function"""
    print("="*80)
    print("  UNIVERSAL FORM FILLER")
    print("="*80)
    print("\nThis script will automatically fill and submit web forms using")
    print("the configuration from field_mapping.json")
    print("="*80)
    
    # Check if mapping file exists
    if not os.path.exists('field_mapping.json'):
        print("\n[ERROR] field_mapping.json not found!")
        print("\nPlease run form_inspector.py first to generate the mapping file.")
        return
    
    # Create form filler
    filler = UniversalFormFiller(
        mapping_file='field_mapping.json',
        csv_file='data_sample.csv'
    )
    
    # Load mapping
    if not filler.load_mapping():
        print("\n[ERROR] Could not load mapping configuration")
        return
    
    print("\n[OPTIONS]")
    print("1. Test with first record")
    print("2. Process all records")
    print("3. Process specific record")
    
    choice = input("\nEnter your choice (1-3): ").strip()
    
    if choice == '1':
        print("\n[TEST MODE] Processing first record...")
        filler.test_single_record(record_index=0)
    elif choice == '2':
        confirm = input("\n⚠️  WARNING: This will submit ALL records. Continue? (yes/no): ").strip().lower()
        if confirm == 'yes':
            print("\n[FULL MODE] Processing all records...")
            filler.process_all_records()
        else:
            print("\nCancelled.")
    elif choice == '3':
        try:
            index = int(input("Enter record index (0-based): ").strip())
            print(f"\n[TEST MODE] Processing record {index}...")
            filler.test_single_record(record_index=index)
        except ValueError:
            print("\n[ERROR] Invalid index")
    else:
        print("\n[ERROR] Invalid choice")


if __name__ == "__main__":
    main()
