from flask import Flask, render_template, request, send_file
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import io

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/generate-invoice', methods=['POST'])
def generate_invoice():
    business_name = request.form.get('business_name')
    gstin = request.form.get('gstin')
    client_name = request.form.get('client_name')
    invoice_date = request.form.get('invoice_date')
    invoice_no = request.form.get('invoice_no')
    gst_rate = float(request.form.get('gst_rate') or 0)
    
    items = request.form.getlist('item_name[]')
    quantities = request.form.getlist('quantity[]')
    prices = request.form.getlist('price[]')

    buffer = io.BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter

    # Header Design
    pdf.setFont("Helvetica-Bold", 20)
    pdf.drawString(50, height - 60, business_name.upper())
    
    pdf.setFont("Helvetica", 10)
    y_header = height - 78
    if gstin and gstin.strip():
        pdf.drawString(50, y_header, f"GSTIN: {gstin.upper()}")
        y_header -= 15
    pdf.drawString(50, y_header, f"Invoice No: #{invoice_no}")
    pdf.drawString(50, y_header - 15, f"Date: {invoice_date}")

    # Client Details
    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(50, y_header - 45, "Bill To:")
    pdf.setFont("Helvetica", 12)
    pdf.drawString(50, y_header - 63, client_name)

    # Table Header
    y = y_header - 105
    pdf.setFont("Helvetica-Bold", 11)
    pdf.drawString(50, y, "Item / Service Description")
    pdf.drawString(300, y, "Qty")
    pdf.drawString(370, y, "Price")
    pdf.drawString(460, y, "Total")
    
    pdf.line(50, y - 8, 550, y - 8)
    y -= 28

    # Items Loop
    pdf.setFont("Helvetica", 11)
    subtotal = 0

    for item, qty, price in zip(items, quantities, prices):
        if item.strip():
            q = int(qty)
            p = float(price)
            total = q * p
            subtotal += total

            pdf.drawString(50, y, item)
            pdf.drawString(300, y, str(q))
            pdf.drawString(370, y, f"Rs. {p:.2f}")
            pdf.drawString(460, y, f"Rs. {total:.2f}")
            y -= 22

    # Subtotal, GST & Grand Total
    gst_amount = (subtotal * gst_rate) / 100
    grand_total = subtotal + gst_amount

    pdf.line(50, y, 550, y)
    y -= 22
    pdf.setFont("Helvetica", 11)
    pdf.drawString(350, y, "Subtotal:")
    pdf.drawString(460, y, f"Rs. {subtotal:.2f}")

    if gst_rate > 0:
        y -= 20
        pdf.drawString(350, y, f"GST ({gst_rate:g}%):")
        pdf.drawString(460, y, f"Rs. {gst_amount:.2f}")

    y -= 25
    pdf.setFont("Helvetica-Bold", 13)
    pdf.drawString(350, y, "Grand Total:")
    pdf.drawString(460, y, f"Rs. {grand_total:.2f}")

    # Footer
    pdf.setFont("Helvetica-Oblique", 9)
    pdf.drawString(50, 50, "Thank you for your business! Generated via Free Invoice Tool.")

    pdf.save()
    buffer.seek(0)

    return send_file(
        buffer,
        as_attachment=True,
        download_name=f"Invoice_{invoice_no}.pdf",
        mimetype='application/pdf'
    )

if __name__ == '__main__':
    app.run(debug=True)
