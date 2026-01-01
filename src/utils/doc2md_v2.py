import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
import re
import markdownify
import shutil
from spire.doc import Document, FileFormat
from src.contants.contants import DOCS_DIRECTORY, DATA_DIRECTORY
from src.utils.question_type import type_heading_md


def convert_html_to_markdown(input_html_file, output_md_file):
    """Convert HTML file to Markdown and save it."""
    with open(input_html_file, 'r', encoding='utf-8') as file:
        html_text = file.read()

    markdown_text = markdownify.markdownify(html_text)

    with open(output_md_file, 'w', encoding='utf-8') as file:
        file.write(markdown_text)

    print(f"Converted HTML to Markdown: {output_md_file}")


def cut_md_file(lines: [str]):
    max_line = 10
    final_array = []
    cur = 0
    curr_arr = ""
    for i in range(len(lines)):
        if i == len(lines) - 1:
            curr_arr = curr_arr + lines[i]
            final_array.append(curr_arr)
        else:
            curr_arr = curr_arr + lines[i]
            cur = cur + 1
            if cur >= max_line and lines[i + 1][0] != '|':
                cur = 0

                final_array.append(curr_arr)
                curr_arr = ""

    return final_array


def extract_headings_as_text(text):
    """
    Lọc ra các heading từ một đoạn văn hoặc tài liệu Markdown và trả về dưới dạng văn bản.
    """
    headings = []
    lines = text.split("\n")

    for line in lines:
        if line.startswith("#"):
            headings.append(line.strip())

    return "\n".join(headings)


def update_markdown_headings(file_path, output_path):
    """Update Markdown headings and clean up text formatting."""
    with open(file_path, 'r', encoding='utf-8') as file:
        lines = file.readlines()

    # Remove empty lines
    lines = [line for line in lines if line.strip()]
    final_array = cut_md_file(lines)
    print(final_array[len(final_array)-1])

    md_chunk = [type_heading_md("", "", final_array[0])]
    cur_heading = ""
    for i in range(1, len(final_array)):
        cur_heading = cur_heading + extract_headings_as_text(md_chunk[i - 1])
        md_chunk.append(type_heading_md(cur_heading, md_chunk[i - 1], final_array[i]))
        print(i)
        print(md_chunk[i - 1])


class DocumentParser:
    def __init__(self, input_dir=DOCS_DIRECTORY, output_dir='src/documents/test_md'):
        self.input_dir = input_dir
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def parse_documents(self):
        """Main function to parse all .docx files, convert and update them to Markdown."""
        try:
            for filename in os.listdir(self.input_dir):
                if filename.endswith('.docx') and filename == 'Quy trinh PH PTPM.docx':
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
        except Exception as e:
            print(e)
            print("Error in parsing")


# Usage
if __name__ == "__main__":
    parser = DocumentParser()
    parser.parse_documents()
