import os, fitz
from openai import OpenAI
from datetime import datetime
from dotenv import load_dotenv

def main(API_KEY,
        INPUT_FOLDER = "input_laws",
        OUTPUT_FOLDER = "output_quiz",
        MODEL = "gpt-4.1"):
    
    files = get_pdf_input_path(INPUT_FOLDER)
    for f in files:
        base_name = os.path.splitext(f)[0]
        path = os.path.join(INPUT_FOLDER, f)
        print(f"Processing: {f}")

        law_text = get_pdf_content(path)
        prompt = build_prompt(base_name, law_text[:2000])
        quiz = generate_quiz(API_KEY, prompt, MODEL)
        generate_output(OUTPUT_FOLDER, base_name, quiz)

    return None

def get_pdf_input_path(INPUT_FOLDER):
    return [f for f in os.listdir(INPUT_FOLDER) if f.endswith(".pdf")]

def get_pdf_content(file_path):
    doc = fitz.open(file_path)
    text = ""
    for page in doc:
        text += page.get_text()
    return text

def build_prompt(title, input_text):
    return f"""以下の法律文章から、5問の四択問題（選択肢A〜D）を日本語で作成してください。
各問題には：  
- 質問文  
- A〜Dの選択肢  
- 正解  
- 法律からの引用（引用元の内容を簡潔に）  
を含めてください。

【法名】{title}
【法律本文（抜粋）】
{input_text}"""

def generate_quiz(API_KEY, prompt, MODEL):
    client = OpenAI(api_key=API_KEY)

    response = client.responses.create(
    model=MODEL,
    input=prompt
)
    
    return response['choices'][0]['message']['content']

def generate_output(OUTPUT_FOLDER, title, quiz_text):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M")
    quiz_file = os.path.join(OUTPUT_FOLDER, f"quiz_{title}_{timestamp}.md")
    with open(quiz_file, "w", encoding="utf-8") as f:
        f.write(quiz_text)

    print(f"Quiz saved: {quiz_file}")
    return None

if __name__ == "__main__":
    load_dotenv("law2quiz.env")
    main(API_KEY = os.getenv("OPEN_AI_KEY"))