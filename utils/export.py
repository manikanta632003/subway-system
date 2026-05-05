import pandas as pd
from fpdf import FPDF

def generate_pdf_report(df, title="Subway Ridership Report"):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("helvetica", 'B', 16)
    pdf.cell(0, 10, text=title, align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(10)
    
    # Table header
    pdf.set_font("helvetica", 'B', 10)
    columns = list(df.columns)
    
    # Calculate column widths (distribute evenly)
    usable_width = 190
    col_width = usable_width / len(columns)
    
    for col in columns:
        pdf.cell(col_width, 10, text=str(col).upper(), border=1, align="C")
    pdf.ln()
    
    # Table rows
    pdf.set_font("helvetica", '', 10)
    for index, row in df.iterrows():
        for col in columns:
            pdf.cell(col_width, 10, text=str(row[col]), border=1, align="C")
        pdf.ln()
        
    return bytes(pdf.output())
