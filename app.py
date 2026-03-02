import streamlit as st
import fitz  # PyMuPDF
import io
import os

# Optimize for Mobile: Use 'centered' layout
st.set_page_config(page_title="Label Resizer Tool", layout="centered")

# Custom CSS to make buttons larger on mobile touchscreens
st.markdown("""
    <style>
    div.stButton > button:first-child {
        width: 100%;
        height: 3em;
        font-size: 20px;
    }
    </style>
    """, unsafe_allow_html=True)  # <-- FIXED KEYWORD HERE

st.title("🏷️ Label Resizer")
st.write("Upload a Meesho PDF to create an A4-ready 4x6 label.")

uploaded_file = st.file_uploader("Choose your Meesho PDF", type="pdf")

if uploaded_file is not None:
    # Dynamic Naming Logic (Last 5 chars + _resized)
    base_name = os.path.splitext(uploaded_file.name)[0]
    last_five = base_name[-5:]
    new_filename = f"{last_five}_resized.pdf"
    
    # Process PDF
    input_bytes = uploaded_file.read()
    doc = fitz.open(stream=input_bytes, filetype="pdf")
    
    page = doc[0]
    crop_rect = fitz.Rect(0, 0, page.rect.width, page.rect.height * 0.75) 
    
    new_doc = fitz.open()
    a4_page = new_doc.new_page(width=595, height=842)
    
    # 4x6 target box centered
    width_pts, height_pts = 288, 470 
    target_rect = fitz.Rect((595-288)/2, (842-470)/2, (595+288)/2, (842+470)/2)
    
    a4_page.show_pdf_page(target_rect, doc, 0, clip=crop_rect)
    a4_page.draw_rect(target_rect, color=(0.7, 0.7, 0.7), width=1)
    
    output_buffer = io.BytesIO()
    new_doc.save(output_buffer)
    new_doc.close()
    doc.close()
    
    st.success(f"✅ Ready: {new_filename}")
    
    # Mobile-friendly full-width download button
    st.download_button(
        label="📥 Download PDF to Print",
        data=output_buffer.getvalue(),
        file_name=new_filename,
        mime="application/pdf",
        use_container_width=True
    )