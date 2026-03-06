import streamlit as st
from docx import Document
from ebooklib import epub
import io

st.title("Gộp DOCX và chuyển sang EPUB")

# Upload nhiều file DOCX
uploaded_files = st.file_uploader(
    "Tải lên các file DOCX (tối đa 100 file)", 
    type=["docx"], 
    accept_multiple_files=True
)

if uploaded_files:
    if len(uploaded_files) > 100:
        st.error("⚠️ Chỉ được tải tối đa 100 file.")
    else:
        # Nút xử lý
        if st.button("Gộp và chuyển đổi sang EPUB"):
            # Gộp nội dung DOCX
            merged_doc = Document()
            for file in uploaded_files:
                doc = Document(file)
                for element in doc.element.body:
                    merged_doc.element.body.append(element)

            # Lưu DOCX tạm
            merged_buffer = io.BytesIO()
            merged_doc.save(merged_buffer)
            merged_buffer.seek(0)

            # Tạo EPUB
            book = epub.EpubBook()
            book.set_identifier("id123456")
            book.set_title("Tài liệu gộp")
            book.set_language("vi")
            book.add_author("Ứng dụng Streamlit")

            # Nội dung EPUB
            merged_text = ""
            for file in uploaded_files:
                doc = Document(file)
                for para in doc.paragraphs:
                    merged_text += para.text + "\n"

            # Thay thế xuống dòng bằng <br/> trước khi đưa vào f-string
            safe_text = merged_text.replace("\n", "<br/>")

            chapter = epub.EpubHtml(title="Nội dung", file_name="chap_1.xhtml", lang="vi")
            chapter.content = f"<h1>Tài liệu gộp</h1><p>{safe_text}</p>"
            book.add_item(chapter)

            # Thêm cấu trúc EPUB
            book.toc = (chapter,)
            book.spine = ["nav", chapter]
            book.add_item(epub.EpubNcx())
            book.add_item(epub.EpubNav())

            # Xuất EPUB
            epub_buffer = io.BytesIO()
            epub.write_epub(epub_buffer, book)
            epub_buffer.seek(0)

            # Cho phép tải xuống
            st.download_button(
                label="📥 Tải EPUB",
                data=epub_buffer,
                file_name="merged.epub",
                mime="application/epub+zip"
            )

            st.download_button(
                label="📥 Tải DOCX gộp",
                data=merged_buffer,
                file_name="merged.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            )