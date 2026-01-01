import os
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
import re
import markdownify
import shutil
from spire.doc import Document, FileFormat
from src.contants.contants import DOCS_DIRECTORY, DATA_DIRECTORY


def convert_html_to_markdown(input_html_file, output_md_file):
    """Convert HTML file to Markdown and save it."""
    with open(input_html_file, 'r', encoding='utf-8') as file:
        html_text = file.read()

    markdown_text = markdownify.markdownify(html_text)

    with open(output_md_file, 'w', encoding='utf-8') as file:
        file.write(markdown_text)

    print(f"Converted HTML to Markdown: {output_md_file}")


def update_markdown_headings(file_path, output_path):
    """Update Markdown headings and clean up text formatting."""
    with open(file_path, 'r', encoding='utf-8') as file:
        lines = file.readlines()

    # Remove empty lines
    lines = [line for line in lines if line.strip()]

    updated_lines = []
    i = 0
    while i < len(lines):
        line = lines[i]
        # Remove unwanted content and fix formatting
        line = re.sub(r'!\[.*?\]\(.*?\)', '', line)  # Remove image links
        line = re.sub(r'!\[.*?\]\[.*?\]', '', line)  # Remove ref-style images
        line = re.sub(r'\\([.-])', r'\1', line)  # Unescape characters
        line = re.sub(r'(\b(Chương|Điều)\s+\d+\.)\s+', r'\1 ', line)
        line = re.sub(r'(\d+\.\d*)\s+', r'\1 ', line)
        line = re.sub(r'([a-zA-Z]\))\s+', r'\1 ', line)
        line = re.sub(r'^-\s+', '- ', line)
        text = line.strip()

        # Heading updates based on structure
        if text.startswith("Chương") and (i + 1) < len(lines):
            next_line = lines[i + 1].strip()
            if not (next_line.startswith("Điều") or re.match(r'^\d+\.\d+', next_line) or re.match(r'^\d+\.',
                                                                                                  next_line) or re.match(
                r'^[a-zA-Z]\)', next_line)):
                text += " " + next_line
                i += 1
            updated_lines.append(f"# {text}\n")
        elif text.startswith("Chương"):
            updated_lines.append(f"# {text}\n")
        elif text.startswith("Điều"):
            updated_lines.append(f"## {text}\n")
        elif re.match(r'^\d+\.\d+', text):
            updated_lines.append(f"### {text}\n")
        elif re.match(r'^\d+\.', text):
            updated_lines.append(f"#### {text}\n")
        elif re.match(r'^[a-zA-Z]\)', text):
            updated_lines.append(f"{text}\n")
        else:
            updated_lines.append(line)
        i += 1

    with open(output_path, 'w', encoding='utf-8') as file:
        file.writelines(updated_lines)

    print(f"Updated headings in Markdown: {output_path}")


class DocumentParser:
    def __init__(self, input_dir=DOCS_DIRECTORY, output_dir=DATA_DIRECTORY):
        self.input_dir = input_dir
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def parse_documents(self):
        """Main function to parse all .docx files, convert and update them to Markdown."""
        try:
            for filename in os.listdir(self.input_dir):
                if filename.endswith('.docx'):
                    base_filename = filename[:-5]
                    document = Document()

                    # Convert .docx to HTML
                    document.LoadFromFile(f"{self.input_dir}/{filename}")
                    html_output_path = f"{self.output_dir}/{base_filename}.html"
                    document.SaveToFile(html_output_path, FileFormat.Html)
                    document.Close()

                    # Convert HTML to Markdown
                    md_output_path = f"{self.output_dir}/{base_filename}.md"
                    convert_html_to_markdown(html_output_path, md_output_path)

                    # Update headings in Markdown file
                    update_markdown_headings(md_output_path, md_output_path)

                    # Clean up temporary files
                    os.remove(html_output_path)
                    css_file = f"{self.output_dir}/{base_filename}_styles.css"
                    if os.path.exists(css_file):
                        os.remove(css_file)
                    images_dir = f"{self.output_dir}/{base_filename}_images"
                    if os.path.isdir(images_dir):
                        shutil.rmtree(images_dir)

            print("All documents parsed successfully.")
        except:
            print("Error in parsing")


# Usage
if __name__ == "__main__":
    parser = DocumentParser()
    parser.parse_documents()
