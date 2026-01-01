import os
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..","..")))

import re
import pandas as pd
from ai_models.vncorenlp import get_model


from src.contants.contants import SRC_DIRECTORY


class TextProcessor:
    def __init__(self, dictionary_file_path, stop_word_file_path):
        self.dictionary_file_path = dictionary_file_path
        self.stop_word_file_path = stop_word_file_path
        self.STOP_WORDS = self._load_stop_words()
        self.dictionary = self._load_dictionary()

    def _load_stop_words(self):
        with open(self.stop_word_file_path, 'r', encoding='utf-8') as file:
            lines = file.readlines()
        return [line.strip() for line in lines]

    def _load_dictionary(self):
        output = []
        df = pd.read_excel(self.dictionary_file_path, sheet_name=None)
        for sheet_name in df:
            sheet = df[sheet_name]
            data = sheet.to_dict('list')
            if 'acronym' not in data or 'en' not in data or 'vi' not in data:
                continue
            acronym_list = data['acronym']
            en_list = data['en']
            vi_list = data['vi']
            for i in range(len(acronym_list)):
                acronym = self._get_text_cell(acronym_list[i])
                en = self._get_text_cell(en_list[i])
                vi = self._get_text_cell(vi_list[i])
                output.append({
                    'acronym': acronym,
                    'en': en,
                    'vi': vi
                })


        return output

    @staticmethod
    def _get_text_cell(text):
        text = str(text).strip()
        if text in ['None', 'null', 'nan']:
            return ''
        return text

    def _simple_content(self, text):
        return re.sub(r'  +', ' ', re.sub(r'[.,;:?!_()<>{}\[\]*/+\-=~`“”\'\"\\|\t\n]', ' ', text.lower())).strip()

    def _check_acronyms(self, text: str, check_all: bool):
        text = str(text).lower()
        new_text = text
        acronym_text_list = ''
        en_word_list = []

        for item in self.dictionary:
            acronym = item['acronym'].split(',')
            acronym_text = (item['acronym'] + ', ' + item['en'] + ': ' + item['vi']).replace(', : ', ': ')
            replacement = acronym_text.replace(': ', ', ').strip() + ' '

            for s in acronym:
                if len(s) == 0:
                    continue
                pattern = r'\b' + s.strip().lower() + r'\b'
                if re.findall(pattern, text):
                    acronym_text_list += acronym_text + '\n'
                    new_text = re.sub(pattern, replacement, new_text)
                    if len(item['en'].split(',')) > 0:
                        en_word_list.extend(item['en'].split(','))
                    break

            if check_all and replacement not in acronym_text_list and len(item['en']) > 0:
                en = item['en'].split(',')
                for s in en:
                    pattern = r'\b' + s.strip().lower() + r'\b'
                    if re.findall(pattern, text):
                        acronym_text_list += acronym_text + '\n'
                        new_text = re.sub(pattern, replacement, new_text)
                        if len(item['en'].split(',')) > 0:
                            en_word_list.extend(item['en'].split(','))
                        break

            if check_all and replacement not in acronym_text_list and len(item['vi']) > 0:
                vi = item['vi'].split(',')
                for s in vi:
                    pattern = r'\b' + s.strip().lower() + r'\b'
                    if re.findall(pattern, text):
                        acronym_text_list += acronym_text + '\n'
                        new_text = re.sub(pattern, replacement, new_text)
                        if len(item['en'].split(',')) > 0:
                            en_word_list.extend(item['en'].split(','))
                        break

        en_word_list = list(set(en_word_list))
        new_en_word_list = [en.lower() for en in en_word_list if len(en) > 0]
        return new_text, acronym_text_list, new_en_word_list

    def _get_text_and_acronyms(self,text: str):
        new_text, _, _ = self._check_acronyms(text, True)
        return new_text

    def _get_text_and_synonym(self,text: str):
        synonym_text_list = []
        for item in self.dictionary:
            if len(item['acronym']) == 0:
                vi = item['vi'].split(',')
                if len(vi) < 2:
                    continue
                word = ''
                meaning = ''
                for s in vi:
                    pattern = r'\b' + s.strip().lower() + r'\b'
                    if word == '' and re.findall(pattern, text):
                        word = s
                    else:
                        meaning += s + ', '
                if word != '':
                    synonym_text_list.append((word, meaning[:-2].strip()))
        new_text = text.strip().lower()
        for word, meaning in synonym_text_list:
            pattern = r'\b' + word.strip().lower() + r'\b'
            new_text = re.sub(pattern, word + ' (' + meaning + ')', new_text)
        return new_text

    def _get_list_of_acronyms(self,text: str):
        _, acronym_text_list, _ = self._check_acronyms(text, False)
        if len(acronym_text_list.strip()) > 0:
            return acronym_text_list.strip()
        else:
            return ''

    def _split_content(self,text: str, raw_text=None):
        text = self._simple_content(text)
        model = get_model()

        en_word_list = []
        if raw_text:
            _, _, en_word_list = self._check_acronyms(raw_text, True)
            for en_word in en_word_list:
                if en_word in text:
                    text = text.replace(en_word, '')

        output = model.word_segment(text)
        word_list = []
        for s in output:
            for item in s.split():
                item = item.replace('_', ' ').lower()
                if len(item) > 15:
                    word_list.extend(item.split())
                else:
                    word_list.append(item)
        new_word_list = []
        for word in word_list:
            if word not in self.STOP_WORDS and word not in new_word_list:
                new_word_list.append(word)
        return new_word_list + en_word_list
    def _replace_with_synonyms(self, words):
        """
        Thay thế các từ trong danh sách acronym thành từ trong cột 'vi' tương ứng.

        Args:
            words (list): Danh sách các từ cần xử lý.

        Returns:
            list: Danh sách từ đã thay thế.
        """
        synonym_map = {}

        for item in self.dictionary:
            # Kiểm tra các từ viết tắt (acronym)
            if len(item['acronym']) > 0 and len(item['vi']) > 0:
                acronym_list = item['acronym'].split(',')
                primary_word = item['vi'].split(',')[0].strip()  # Lấy từ đầu tiên trong 'vi' làm chính

                # Tạo ánh xạ từ acronym sang từ tiếng Việt chính
                for acronym in acronym_list:
                    synonym_map[acronym.strip().lower()] = primary_word

        print("Synonym Map (Acronyms -> Vietnamese):", synonym_map)

        # Thay thế các từ trong danh sách đầu vào
        return [synonym_map.get(word.lower(), word) for word in words]

    def clean_and_replace_text(self, text):
        """
        Thay thế các từ bằng từ đồng nghĩa hoặc từ cột 'vi' trước,
        sau đó loại bỏ các từ dừng.

        Args:
            text (str): Văn bản đầu vào.

        Returns:
            list: Danh sách từ đã xử lý.
        """
        # Bước 1: Chuẩn hóa văn bản
        text = self._simple_content(text)

        # Bước 2: Tách từ và thay thế từ trong 'acronym' bằng từ 'vi'
        words = text.split()
        words = self._replace_with_synonyms(words)  # Thay thế trước

        # Bước 3: Loại bỏ các từ dừng
        cleaned_words = [word for word in words if word not in self.STOP_WORDS]

        return cleaned_words

    def process_text(self, text: str):

        processed_words=self.clean_and_replace_text(text)
        return ' '.join(processed_words)
    def get_main_words(self,text: str):

        new_text =self._get_text_and_acronyms(text)
        word_list = self._split_content(new_text, text)
        print(word_list)


if __name__ == "__main__":
    processor = TextProcessor(
        dictionary_file_path=SRC_DIRECTORY + "/contants/dictionary.xlsx",
        stop_word_file_path=SRC_DIRECTORY + "/contants/vietnamese-stopwords.txt"
    )

    # Văn bản đầu vào
    input_text = "Tôi muốn biết quy trình bàn giao phần mềm bên WBS"

    # Xử lý văn bản
    processed_text = processor.get_main_words(input_text)
    print(processed_text)
