#!/usr/bin/env python
# coding: utf-8

# In[ ]:


import os
import re
import shutil
import io
from PyPDF2 import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.colors import Color
from io import BytesIO
import streamlit as st
import zipfile

# ---------- CORE LOGIC ----------

def create_watermark(watermark_text):
    """Create a watermark PDF with the specified text."""
    packet = BytesIO()
    can = canvas.Canvas(packet, pagesize=letter)
    can.setFont("Helvetica-Bold", 40)
    red_color = Color(1, 0, 0, alpha=0.5)
    can.setFillColor(red_color)
    width, height = letter
    can.saveState()
    can.translate(width / 2, height / 2)
    can.rotate(45)
    can.drawCentredString(0, 0, watermark_text)
    can.restoreState()
    can.save()
    packet.seek(0)
    return PdfReader(packet)


def add_watermark_to_pdf(input_pdf_bytes, watermark_reader, watermark_text):
    """Apply watermark to all pages and return new PDF bytes."""
    reader = PdfReader(BytesIO(input_pdf_bytes))
    writer = PdfWriter()
    for page in reader.pages:
        page.merge_page(watermark_reader.pages[0])
        writer.add_page(page)

    output_stream = BytesIO()
    writer.write(output_stream)
    output_stream.seek(0)
    return output_stream


def contains_valid_pattern(filename):
    """Check if filename contains valid pattern XXYYY or YYXX."""
    pattern = r"\d{2}[A-Za-z]{3}|[A-Za-z]{2}\d{2}"
    return bool(re.search(pattern, filename))


# ---------- STREAMLIT UI ----------

st.title("📄 Program za žigosanje atestov")
st.write("""
### 📄 Navodila

Naloži **PDF datoteke**.  
Ime datoteke mora biti v formatu **25ABC**.  

💧 Program bo dodal **vodni žig**.  

Izdelal **U. Mikuš** za potrebe **Šraml d.o.o.**  
**Verzija 1.0 – 10/2025**
""")


uploaded_files = st.file_uploader("Naloži datoteke", type=["pdf"], accept_multiple_files=True)

if uploaded_files:
    st.write(f"📂 Naloženih datotek: {len(uploaded_files)}")

    # Prepare in-memory ZIP file
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, "w") as zipf:
        for uploaded_file in uploaded_files:
            filename = uploaded_file.name
            file_bytes = uploaded_file.read()

            if contains_valid_pattern(filename):
                watermark_text = filename[:5]

                watermark_reader = create_watermark(watermark_text)
                result_pdf = add_watermark_to_pdf(file_bytes, watermark_reader, watermark_text)

                # Add to ZIP
                output_filename = f"{os.path.splitext(filename)[0]}_w.pdf"
                zipf.writestr(output_filename, result_pdf.getvalue())

                st.success(f"✅ Obdelano: {filename} (vodni žig: {watermark_text})")
            else:
                st.warning(f"⚠️ Preskočeno: {filename} — neveljaven vzorec imena datoteke.")

    # Finalize ZIP
    zip_buffer.seek(0)
    st.download_button(
        label="⬇️ Prenesi vse obdelane datoteke (ZIP)",
        data=zip_buffer,
        file_name="obdelani_PDFji.zip",
        mime="application/zip",
    )
# In[ ]:




