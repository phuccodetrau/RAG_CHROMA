import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from datetime import datetime
from dotenv import load_dotenv
from langchain_text_splitters import MarkdownHeaderTextSplitter
from src.contants.contants import DATA_DIRECTORY
from langchain_text_splitters import RecursiveCharacterTextSplitter


class Chunking:
    def __init__(self, document_path=DATA_DIRECTORY,
                 context="Trả lời bằng tiếng việt, đưa ra một đoạn tổng hợp ngắn."):
        # Load environment variables
        load_dotenv()
        self.open_api_key = os.environ.get('OPEN_APIKEY')
        self.document_path = document_path
        self.context = context
        self.chunk_size = int(os.environ.get('CHUNK_SIZE'))
        self.chunk_overlap = int(os.environ.get('CHUNK_OVERLAP'))

    def _split_and_summarize_document(self, filename):
        """Read and split a Markdown document, then summarize each section."""
        data = []
        metadata = []

        with open(f"{self.document_path}/{filename}", 'r', encoding='utf-8') as file:
            markdown_document = file.read()

        headers_to_split_on = [("#", "Header 1"), ("##", "Header 2"), ("###", "Header 3"), ("####", "Header 4")]
        markdown_splitter = MarkdownHeaderTextSplitter(headers_to_split_on)
        md_header_splits = markdown_splitter.split_text(markdown_document)

        text_splitter = RecursiveCharacterTextSplitter(
            separators=[
                "\n\n",
                "\n",
                ".",
            ],
            chunk_size=self.chunk_size, chunk_overlap=self.chunk_overlap
        )
        splits = text_splitter.split_documents(md_header_splits)

        for md_header_split in splits:
            content = md_header_split.page_content
            mts = md_header_split.metadata
            for document in md_header_splits:
                text = document.page_content
                if content in text:
                    mts['raw_text'] = text
                    break
            header_order = ["Header 4", "Header 3", "Header 2", "Header 1"]

            for header in header_order:
                for item in mts:
                    if header == item:
                        content = f"Tiêu đề: {mts[item]} có nội dung là: {content}"

            content = f"Tài liệu {filename[:-3]} có nội dung là: {content}"
            # summary_content = self._get_summary(content=content)
            content_with_summary = f"{content}"

            data.append(content_with_summary)
            # mts['summary'] = summary_content

            metadata.append(mts)

        return data, metadata

    def chunking_documents(self):
        """Process all Markdown documents in the specified directory."""
        all_data = []
        all_metadata = []
        for filename in os.listdir(self.document_path):
            print(f"Chunking file {filename}")
            if filename.endswith('.md'):
                data, metadata = self._split_and_summarize_document(filename)
                all_data.extend(data)
                all_metadata.extend(metadata)
        current_time = datetime.now().strftime("%Y%m%d%H%M%S")
        ids = [f"{current_time}_{i}" for i in range(1, len(all_data) + 1)]

        return all_data, all_metadata, ids



