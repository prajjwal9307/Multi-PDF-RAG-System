import fitz
import os


def save_uploaded_file(uploaded_file, user_id):

    user_folder = os.path.join(
        "data",
        user_id
    )

    os.makedirs(
        user_folder,
        exist_ok=True
    )

    file_name = os.path.basename(
        uploaded_file.name
    )

    file_path = os.path.join(
        user_folder,
        file_name
    )

    with open(file_path, "wb") as f:
        f.write(uploaded_file.getbuffer())

    return file_path

def extract_text_from_pdf(
        pdf_path,
        file_name
):

    pages = []

    doc = fitz.open(pdf_path)

    for page_num, page in enumerate(doc):

        text = page.get_text()

        if text.strip():

            pages.append(
                {
                    "text": text,
                    "page_number": page_num + 1,
                    "file_name": file_name
                }
            )

    doc.close()

    return pages