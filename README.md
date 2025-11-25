# 🤖 Smart Automated Web Form Filler Bot

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![Selenium](https://img.shields.io/badge/Selenium-4.0%2B-green)
![License](https://img.shields.io/badge/License-MIT-orange)
![Author](https://img.shields.io/badge/Author-UsmanDevX-purple)

**Universal Form Automation** is a powerful, open-source Python tool designed to automatically fill and submit **ANY** web form using data from a CSV file. Whether you're applying for jobs, filling out surveys, or processing data entry tasks, this tool saves you hours of repetitive work.

## ✨ Features

- **Universal Compatibility**: Works with Zoho, Google Forms, Typeform, and custom HTML forms.
- **Smart Field Detection**: Automatically detects text inputs, dropdowns, textareas, and file uploads.
- **CSV Integration**: Maps your CSV data columns directly to form fields.
- **Intelligent Mapping**: Handles dropdown value mismatches (e.g., maps "USA" in CSV to "United States" in form).
- **File Upload Support**: Automatically uploads resumes or documents.
- **No Coding Required**: Simple JSON configuration for non-technical users.

## 🚀 Quick Start

### 1. Installation

Clone the repository and install dependencies:

```bash
git clone https://github.com/usmandevxo/Smart-Automated-Web-Form-Filler-Bot.git
cd Smart-Automated-Web-Form-Filler-Bot
pip install -r requirements.txt
```

### 2. Setup Your Data

1. Place your data in `data_sample.csv` (or create your own CSV).
2. If you have files to upload (e.g., resumes), put them in an `attachments/` folder.

### 3. Inspect Your Form

Run the quick setup script to analyze your target form:

```bash
python quickstart.py
```

You will be asked for:
- **Form URL**: The web address of the form you want to automate.

The script will generate a `field_mapping.json` file containing all detected fields.

### 4. Configure Mapping

Open `field_mapping.json` and configure the fields you want to fill:

```json
{
  "field_label": "First Name",
  "enabled": true,          // Change to true
  "csv_column": "FirstName" // Match your CSV column header
}
```

### 5. Run the Automation

Start filling forms:

```bash
python fill_form.py
```

Choose **Option 1** to test with the first record, or **Option 2** to process your entire CSV file.

## 📂 Project Structure

- `quickstart.py`: Entry point for setting up a new form.
- `inspect_form.py`: Core logic for analyzing web forms.
- `fill_form.py`: Main script that performs the automation.
- `field_mapping.json`: Configuration file linking CSV data to form fields.
- `data_sample.csv`: Example data file.

## 🛠️ Advanced Configuration

### Dropdown Value Mapping
If your CSV data doesn't match the form's dropdown options exactly, use `value_mapping`:

```json
{
  "field_label": "Country",
  "field_type": "dropdown",
  "enabled": true,
  "csv_column": "Country",
  "value_mapping": {
    "USA": "United States",
    "UK": "United Kingdom"
  }
}
```

## 💡 Need Custom Features?

I am available for custom development and automation projects!

- **⚡ Feature Requests**: Missing a feature? Open an issue or contact me, and I'll add it within **24 hours**.
- **💼 Hire Me**: I am a **Web Developer** specializing in **Custom Solutions**. OR Need a custom automation bot, scraper, or full-stack application?
- **🌐 Website**: [usmandevx.com](https://usmandevx.com/)
- **📧 Contact**: Reach out via my website for real-time collaboration.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---
*Keywords: python form automation, selenium form filler, auto fill web forms, csv to web form, automated data entry, python selenium script, usmandevx*
