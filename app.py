import streamlit as st
import fitz  # PyMuPDF
import io
import os

st.set_page_config(page_title="Label Resizer Tool", layout="centered")

# Custom CSS for mobile-friendly buttons
st.markdown("""
    <style>
    div.stButton > button:first-child { width: 100%; height: 3em; font-size: 20px; }
    .reset-button > button { background-color: #ff4b4b; color: white; border-color: #ff4b4b; }
    </style>
    """, unsafe_allow_html=True)

st.title("🏷️ Label Resizer")
st.write("Upload Meesho PDFs to create A4-ready labels (2 per page for bulk).")

# File uploader
uploaded_files = st.file_uploader("Choose your Meesho PDF(s)", type="pdf", accept_multiple_files=True)

if uploaded_files:
    # 1. Single File Logic
    if len(uploaded_files) == 1:
        file = uploaded_files[0]
        base_name = os.path.splitext(file.name)[0]
        new_filename = f"{base_name[-5:]}_resized.pdf"
        
        doc = fitz.open(stream=file.read(), filetype="pdf")
        page = doc[0]
        crop_rect = fitz.Rect(0, 0, page.rect.width, page.rect.height * 0.75) 
        
        new_doc = fitz.open()
        a4_page = new_doc.new_page(width=595, height=842)
        target_rect = fitz.Rect((595-288)/2, (842-470)/2, (595+288)/2, (842+470)/2)
        
        a4_page.show_pdf_page(target_rect, doc, 0, clip=crop_rect)
        a4_page.draw_rect(target_rect, color=(0.7, 0.7, 0.7), width=1)
        
        output_buffer = io.BytesIO()
        new_doc.save(output_buffer)
        new_doc.close()
        doc.close()
        
        st.success(f"✅ Ready: {new_filename}")
        st.download_button(label="📥 Download PDF", data=output_buffer.getvalue(), file_name=new_filename, mime="application/pdf", use_container_width=True)

    # 2. Bulk Upload: 2 Labels per A4 Page
    else:
        first_file_name = os.path.splitext(uploaded_files[0].name)[0]
        new_filename = f"{first_file_name[-5:]}_2in1_bulk.pdf"
        combined_doc = fitz.open()
        
        for i in range(0, len(uploaded_files), 2):
            a4_page = combined_doc.new_page(width=595, height=842)
            
            # Label 1 (Top)
            file1 = uploaded_files[i]
            src1 = fitz.open(stream=file1.read(), filetype="pdf")
            top_rect = fitz.Rect((595-288)/2, 40, (595+288)/2, 40+470)
            a4_page.show_pdf_page(top_rect, src1, 0, clip=fitz.Rect(0, 0, src1[0].rect.width, src1[0].rect.height * 0.75))
            a4_page.draw_rect(top_rect, color=(0.7, 0.7, 0.7), width=1)
            src1.close()

            # Label 2 (Bottom)
            if i + 1 < len(uploaded_files):
                file2 = uploaded_files[i+1]
                src2 = fitz.open(stream=file2.read(), filetype="pdf")
                bottom_rect = fitz.Rect((595-288)/2, 430, (595+288)/2, 430+470)
                a4_page.show_pdf_page(bottom_rect, src2, 0, clip=fitz.Rect(0, 0, src2[0].rect.width, src2[0].rect.height * 0.75))
                a4_page.draw_rect(bottom_rect, color=(0.7, 0.7, 0.7), width=1)
                src2.close()

        output_buffer = io.BytesIO()
        combined_doc.save(output_buffer)
        combined_doc.close()
        
        st.success(f"✅ Created 2-in-1 PDF for {len(uploaded_files)} labels.")
        st.download_button(label="📥 Download 2-in-1 PDF", data=output_buffer.getvalue(), file_name=new_filename, mime="application/pdf", use_container_width=True)

    # Reset Button
    st.divider()
    if st.button("🔄 Clear and Restart", type="secondary", use_container_width=True):
        st.rerun()