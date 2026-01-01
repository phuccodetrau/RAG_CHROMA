import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
import json
from src.utils.chatpgt_gen import ChatGPTGen


def create_message(system_contents: str, user_contents: str, histories=None):
    messages = [{
        "role": "system",
        "content": [{"type": "text",
                     "text": f'{system_contents}'}]
    }]
    if histories:
        for history in histories:
            messages.append({
                "role": history["role"],
                "content": [{'type': "text",
                             "text": history['content']}]
            })

    messages.append({
        "role": "user",
        "content": [{"type": "text",
                     "text": f'{user_contents}'}]
    })
    return messages


class QuestionType:
    def __init__(self):
        self.client = ChatGPTGen()

    def question_classification(self, question: str) -> str:
        system_contents = (
            "1.Bạn đang đóng vai trò là một chatbot\n"
            "2. Bạn được xây dựng để trả lời các câu hỏi liên quan đến các chính sách của tập đoàn Viễn thông quân đội Viettel.\n"
            "3.Đọc câu hỏi mà tôi đưa ra.\n"
            "4. Xác định câu hỏi được đưa ra có phải câu chào hỏi thông thường (để làm quen, giới thiệu) hay không\n"
            "5. Nếu là câu chào hỏi thông thường, hãy trả lời là 'false'\n"
            "6. Nếu là câu hỏi về kiến thức, hãy trả về 'true'\n"
            "7. Chỉ trả lời là 'true' hoặc 'false'\n"
            "8. Không được thêm thông tin gì ngoài ngữ cảnh tôi cung cấp")

        messages = create_message(system_contents, user_contents=question)
        return self.client.default_chat_completion(messages)

    def improve_question(self, question: str) -> str:
        system_contents = (
            "1. Bạn đang đóng vai trò là một chatbot"
            "2. Bạn được xây dựng để trả lời các câu hỏi liên quan đến các chính sách của tập đoàn"
            "3. Tóm tắt câu hỏi được đưa ra.\n"
            "4. Đưa ra đối tượng tôi cần tìm kiếm từ câu hỏi đó.\n"
            "5. Trả kết quả về dạng json chứa hai đối tượng là summary và item, tương ứng với 1 và 2.\n"
            "6. Chỉ đưa ra nội dung tôi yêu cầu, không trả lời gì thêm.\n"
            "7. Không được thêm thông tin gì ngoài ngữ cảnh tôi cung cấp.\n"
        )

        messages = create_message(system_contents, user_contents=question)
        return self.client.default_chat_completion(messages)

    def query_greeting(self, question: str) -> str:
        system_contents = (
            "1. Bạn đang đóng vai trò là một chatbot\n"
            "3. Bạn được xây dựng để trả lời các câu hỏi liên quan đến các chính sách của tập đoàn\n"
            "4. Đứng trên các vai trò trên, bạn hãy trả lời câu chào hỏi dưới đây khi người dùng gặp bạn.\n"
            "5. Trả lời bằng tiếng việt."
        )

        messages = create_message(system_contents, user_contents=question)
        return self.client.default_chat_completion(messages)

    def query_relevant_question(self, question: str, info):
        """
            Struct of histories: a array of question and answer of system.
            Example: histories=[
                        {"role": "user", "content": "message 1 content."},
                        {"role": "assistant", "content": "message 2 content"},
                        {"role": "user", "content": "message 3 content"},
                        {"role": "assistant", "content": "message 4 content."},
                        {"role": "user", "content": "message 5 content."}
                         ],
            """

        system_contents = (
            "1.Bạn đang đóng vai trò là một chatbot"
            "2. Bạn được xây dựng để trả lời các câu hỏi liên quan đến các chính sách của tập đoàn"
            "3. Trả lời bằng tiếng việt.\n"
            "4. Đọc câu hỏi của user và thông tin được cung cấp.\n"
            "5. Từ thông tin được cung cấp, chọn ra 3 thông tin bạn cho là 'Gần nhất' với câu hỏi.\n"
            "6. Từ 3 thông tin đấy sinh ra ba câu hỏi có liên quan và câu trả lời tương ứng theo nội dung bạn đã chọn"
            "7. Trả về các câu hỏi, câu trả lời trên theo thứ tự 1,2,3 dưới dạng Câu hỏi:'abc?', 'Câu trả lời':'xyz'"
            "8. Không được trả về các thông tin không có trong nội dung được tôi cung cấp."
            "9. Không trả lời lại câu hỏi đã cho"

        )
        user_contents = f' Câu hỏi: {question}, Thông tin liên quan:{info}'
        messages = create_message(system_contents, user_contents)

        for chunk in self.client.stream_chat_completion(messages):
            yield chunk

    def get_summary(self, content):
        """Summarize the content using OpenAI's API."""

        system_contents = (
            "1.Bạn đang đóng vai trò là một chatbot"
            "2. Bạn được xây dựng để trả lời các câu hỏi liên quan đến các chính sách của tập đoàn"
            "3. Đọc nội dung được tôi cung cấp và mô tả ngắn gọn lại nội dung đó."
            "4. Bạn không được cung cấp thông tin gì thêm ngoài ngữ cảnh mà tôi cung cấp."
        )
        user_content = f'Mô tả ngắn gọn nội dung sau, ngoài ra không trả lời gì thêm: {content}'
        messages = create_message(system_contents, user_content)
        return self.client.default_chat_completion(messages)

    def hyDE_improve(self, question: str):
        system_contents = (
            "1.Bạn đang đóng vai trò là một chatbot"
            "2. Bạn được xây dựng để trả lời các câu hỏi liên quan đến các chính sách của tập đoàn"
            "3.Đọc câu hỏi được đưa ra\n"
            "4. Viết một đoạn văn trả lời cho câu hỏi đó.\n"
            "5. Trả về đoạn văn chứa câu trả lời, ngoài ra không được đưa ra thêm bất kỳ thông tin gì\n"
            "6. Trả lời bằng tiếng việt\n"
        )
        messages = create_message(system_contents, question)
        return self.client.default_chat_completion(messages, token_output=150)

    def type_heading_md(self, heading_struct, content1, content2) -> str:
        system_contents = (
            "1.Tôi cung cấp cho bạn 3 nội dung: a) cấu trúc heading tôi đã tạo, b) một đoạn văn đã được đánh heading trước (nếu có), c) đoạn văn cần đánh heading. Văn bản trong mục b và mục c là 2 đoạn văn liền kề với nhau.\n"
            "2. Nhiệm vụ của bạn là đọc cấu trúc heading tôi cung cấp, đọc đoạn văn đã được đánh heading trước đó và tạo heading cho đoạn văn tôi cung cấp trong mục c.Nếu không có thông tin từ mục a và b, bạn có thể tự tạo heading cho mục c theo ý bạn.\n"
            "3. Không được thay đổi hoặc thêm bớt nội dung trong văn bản mà tôi đã cung cấp\n"
            "4. Nội dung trong mục c là nối tiếp của mục b, cần xem xét có nên tạo heading khi mở đầu đoạn văn trong mục c hay không"
            "5. Trả về cho đoạn văn sau khi đánh heading dưới dạng file markdown"
            "6. Chỉ trả về văn bản có trong mục c sau khi tạo heading "

        )
        user_content = f'Cấu trúc heading:{heading_struct}. Nội dung văn bản trước đó đã được tạo heading:{content1}. Nội dung văn bản cần tạo heading:{content2}'
        messages = create_message(system_contents, user_content)
        return self.client.default_chat_completion(messages)

    def query_from_chatgpt(self, question: str, info, histories=None):
        """
            Struct of histories: a array of question and answer of system.
            Example: histories=[
                        {"role": "user", "content": "message 1 content."},
                        {"role": "assistant", "content": "message 2 content"},
                        {"role": "user", "content": "message 3 content"},
                        {"role": "assistant", "content": "message 4 content."},
                        {"role": "user", "content": "message 5 content."}
                         ],
            """
        systemt_contents = (
            "1.Bạn đang đóng vai trò là một chatbot"
            "2. Bạn được xây dựng để trả lời các câu hỏi liên quan đến các chính sách của tập đoàn."
            "3. Trả lời bằng tiếng việt.\n"
            "4. Đọc câu hỏi của user và câu trả lời của assistant được cung cấp.\n"
            "5. Đọc câu hỏi được đưa ra. Trả lời  câu hỏi của user,dựa trên câu hỏi của user câu trả lời của assistant trước đó và thông tin được cung cấp ngay phía sau câu hỏi.\n"
            "6. Nếu tìm thấy dữ liệu có liên quan đến câu hỏi, dù ít hay nhiều thì đưa ra câu trả lời tương ứng"
            "7. Nếu không tìm thấy dữ liệu cho câu hỏi thì trả về 'Không tìm thấy dữ liệu về câu hỏi.'"
            "8. Không được trả về thông tin không có trong nội dung mà tôi không cung cấp"

        )

        user_contents = f' Câu hỏi: {question}, Thông tin liên quan:{info}'
        messages = create_message(systemt_contents, user_contents, histories)
        for chunk in self.client.stream_chat_completion(messages):
            yield chunk

    def get_document_query(self, question):
        document_query = []
        hypothetical_document = self.hyDE_improve(question)
        document_query.append(hypothetical_document)

        question_context = self.improve_question(question=question)
        question_context = question_context.replace("'", '"')
        question_context = json.loads(question_context)
        document_query.append(question_context['summary'])
        document_query.append(question_context['item'])
        return document_query
