import os
import sys

import loguru

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import json
import time
import asyncio
from src.utils.question_type import QuestionType
from src.utils.database_manage import DatabaseManager


def query(question: str):
    client = QuestionType()
    try:
        question_type = client.question_classification(question=question)
        if question_type == "true":

            try:

                document_query = client.get_document_query(question)

                database_manager = DatabaseManager()
                document = database_manager.query_collection(questions=document_query)
                with open("chunk.md", "w", encoding="utf-8") as file:
                    file.write(str(document))
                    # for candidate in document:
                    #     file.write(candidate + "\n\n\n\n\n\n")
                # document = database_manager.rerank_candidates(candidate_documents, question)
                collected_result = ""
                for chunk in client.query_from_chatgpt(question=question, info=document):
                    collected_result += chunk
                    yield chunk

                if "Không tìm thấy dữ liệu về câu hỏi." in collected_result:
                    yield "\n"
                    for chunk in client.query_relevant_question(question=question, info=document):
                        yield chunk

            except Exception as err:
                yield f'Error format from answer: {err}'
                loguru.logger.exception(err)
        else:
            answer = client.query_greeting(question=question)
            yield answer
    except Exception as e:
        yield f"Error when query: {e}"
        loguru.logger.exception(e)


async def test():
    questions = [
        "Hello, how are you?",
    ]
    index = 8

    with open("Q&A.md", "a", encoding="utf-8") as file:
        file.write("# Question: \n" + questions[index] + "\n")

    start_time = time.time()
    partial_result = ''
    final_result = ""
    for chunk in query(question=questions[index]):
        if chunk != partial_result:
            print(chunk, end='', flush=False)
            partial_result = chunk
            final_result += (chunk + " ")
    with open("Q&A.md", "a", encoding="utf-8") as file:
        file.write("## Answer: \n" + final_result + "\n")
        file.write("\n\n\n\n")

    print("Process:", time.time() - start_time)


if __name__ == '__main__':
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

    loop = asyncio.get_event_loop()
    try:
        loop.run_until_complete(test())
    finally:
        loop.run_until_complete(loop.shutdown_asyncgens())
        loop.close()
