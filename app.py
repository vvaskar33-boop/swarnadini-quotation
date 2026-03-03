from flask import Flask, request, render_template_string
import datetime
import urllib.parse

app = Flask(__name__)

# --- Simple Number to Words (Indian Style Basic) ---
def number_to_words(n):
    units = ["","One","Two","Three","Four","Five","Six","Seven","Eight","Nine","Ten",
             "Eleven","Twelve","Thirteen","Fourteen","Fifteen","Sixteen",
             "Seventeen","Eighteen","Nineteen"]
    tens = ["","","Twenty","Thirty","Forty","Fifty","Sixty","Seventy","Eighty","Ninety"]

    if n < 20:
        return units[n]
    if n < 100:
        return tens[n//10] + (" " + units[n%10] if n%10 != 0 else "")
    if n < 1000:
        return units[n//100] + " Hundred " + number_to_words(n%100)
    if n < 100000:
        return number_to_words(n//1000) + " Thousand " + number_to_words(n%1000)
    if n < 10000000:
        return number_to_words(n//100000) + " Lakh " + number_to_words(n%100000)
    return str(n)

@app.route("/", methods=["GET","POST"])
def home():

    generated = False
    items = []
    subtotal = gst = freight = total = 0
    customer = address = contact = gstn = ""
    whatsapp_link = ""
    quote_no = ""
    date = ""

    if request.method == "POST":

        generated = True
        quote_no = "SW-" + datetime.datetime.now().strftime("%H%M%S")
        date = datetime.date.today()

        customer = request.form["customer"]
        address = request.form["address"]
        contact = request.form["contact"]
        gstn = request.form.get("gstn","")
        freight = float(request.form.get("freight") or 0)

        itemname_list = request.form.getlist("itemname[]")
        desc_list = request.form.getlist("desc[]")
        qty_list = request.form.getlist("qty[]")
        unit_list = request.form.getlist("unit[]")
        rate_list = request.form.getlist("rate[]")

        for i in range(len(desc_list)):
            qty = float(qty_list[i])
            rate = float(rate_list[i])
            amount = round(qty * rate,2)
            subtotal += amount
            items.append([itemname_list[i], desc_list[i], qty, unit_list[i], f"{rate:.2f}", amount])

        subtotal = round(subtotal,2)
        gst = round(subtotal * 0.18,2)
        total = round(subtotal + gst + freight,2)

        total_words = number_to_words(int(total)) + " Rupees Only"

        # WhatsApp Full Message
        item_text = ""
        for i in items:
            item_text += f"{i[0]} - {i[1]} - Qty:{i[2]} - Rate:{i[4]} - Amt:{i[5]}\\n"

        message = f"""
Quotation No: {quote_no}
Customer: {customer}
Address: {address}
Contact: {contact}

Items:
{item_text}

Total Amount: ₹ {total}
UPI: eazypay.589995080@icici

Regards,
SWARNADINI COMMERCIALS PVT LTD
"""
        encoded = urllib.parse.quote(message)
        whatsapp_link = f"https://wa.me/91{contact[-10:]}?text={encoded}"

    return render_template_string(TEMPLATE,
        generated=generated,
        quote_no=quote_no,
        date=date,
        items=items,
        subtotal=subtotal,
        gst=gst,
        freight=freight,
        total=total,
        total_words=total_words if generated else "",
        customer=customer,
        address=address,
        contact=contact,
        gstn=gstn,
        whatsapp_link=whatsapp_link
    )

TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
<title>Quotation</title>

<style>
@page { size: A4; margin: 15mm; }

body{font-family:Arial;background:#eef2f7;margin:0;padding:20px}
.container{background:white;max-width:900px;margin:auto;padding:25px;box-shadow:0 6px 20px rgba(0,0,0,0.1);position:relative}

.watermark{
position:absolute;
top:50%;
left:50%;
transform:translate(-50%,-50%);
opacity:0.05;
width:650px;
z-index:0;
}

.content{position:relative;z-index:1}

.header{display:flex;justify-content:space-between;border-bottom:2px solid #0b3d91;padding-bottom:10px}
.company-right{text-align:right}
.company-name{font-size:20px;font-weight:bold;color:#0b3d91}
.logo{height:85px}

table{width:100%;border-collapse:collapse;margin-top:15px}
th,td{border:1px solid #333;padding:6px;font-size:13px;text-align:center}
th{background:#0b3d91;color:white}

input{width:100%;padding:6px;font-size:13px;box-sizing:border-box}
button{padding:6px 12px;margin-top:10px;background:#0b3d91;color:white;border:none;cursor:pointer}

.right{text-align:right}

@media print{
.form-section{display:none}
button{display:none}
body{background:white}
.container{box-shadow:none}
}
</style>

<script>
function addRow(){
var table=document.getElementById("itemTable");
var row=table.insertRow(-1);
row.innerHTML=`
<td><input name="itemname[]" required></td>
<td><input name="desc[]" required></td>
<td><input name="qty[]" type="number" step="1" required></td>
<td><input name="unit[]" required></td>
<td><input name="rate[]" type="number" step="0.01" required></td>
<td><button type="button" onclick="deleteRow(this)">X</button></td>`;
}
function deleteRow(btn){
var row=btn.parentNode.parentNode;
row.parentNode.removeChild(row);
}
</script>
</head>

<body>
<div class="container">
<img src="/static/watermark.png" class="watermark">

<div class="content">

<div class="header">
<div>
<img src="/static/logo.png" class="logo">
</div>
<div class="company-right">
<div class="company-name">SWARNADINI COMMERCIALS PVT LTD</div>
<div>KHANDAPADA, BHUBANESWAR</div>
<div>Contact: 9861094322</div>
<div>Email: support@swarnadini.com</div>
</div>
</div>

{% if not generated %}
<div class="form-section">
<h3>Customer Details</h3>
<form method="POST">
Name:<input name="customer" required>
Address:<input name="address" required>
Contact:<input name="contact" required>
GSTN/CIN (Optional):<input name="gstn">

<h3>Items</h3>
<table id="itemTable">
<tr><th>Item</th><th>Description</th><th>Qty</th><th>Unit</th><th>Rate</th><th>Action</th></tr>
<tr>
<td><input name="itemname[]" required></td>
<td><input name="desc[]" required></td>
<td><input name="qty[]" type="number" step="1" required></td>
<td><input name="unit[]" required></td>
<td><input name="rate[]" type="number" step="0.01" required></td>
<td><button type="button" onclick="deleteRow(this)">X</button></td>
</tr>
</table>

<button type="button" onclick="addRow()">+ Add Item</button><br><br>
Freight (Optional):<input name="freight" type="number" step="0.01" value="0"><br><br>
<button type="submit">Generate Quotation</button>
</form>
</div>
{% endif %}

{% if generated %}

<h3>Quotation No: {{quote_no}}</h3>
<b>Date:</b> {{date}}

<h4>Customer Details</h4>
Name: {{customer}}<br>
Address: {{address}}<br>
Contact: {{contact}}<br>
GSTN/CIN: {{gstn}}

<table>
<tr><th>Item</th><th>Description</th><th>Qty</th><th>Unit</th><th>Rate</th><th>Amount</th></tr>
{% for i in items %}
<tr>
<td>{{i[0]}}</td>
<td>{{i[1]}}</td>
<td>{{i[2]}}</td>
<td>{{i[3]}}</td>
<td>{{i[4]}}</td>
<td>{{i[5]}}</td>
</tr>
{% endfor %}
</table>

<table style="margin-top:15px">
<tr><td class="right">Subtotal:</td><td class="right">₹ {{subtotal}}</td></tr>
<tr><td class="right">GST 18%:</td><td class="right">₹ {{gst}}</td></tr>
<tr><td class="right">Freight:</td><td class="right">₹ {{freight}}</td></tr>
<tr><td class="right"><b>Grand Total:</b></td><td class="right"><b>₹ {{total}}</b></td></tr>
</table>

<b>Amount in Words:</b> {{total_words}}

<div style="display:flex;justify-content:space-between;margin-top:20px">
<div>
<h4>Payment Details</h4>
UPI: eazypay.589995080@icici<br><br>
Bank Name: ICICI Bank<br>
Account No: 028405501052<br>
IFSC: ICIC0000284
</div>

<div style="text-align:right">
<img src="https://api.qrserver.com/v1/create-qr-code/?size=140x140&data=upi://pay?pa=eazypay.589995080@icici&pn=SWARNADINI%20COMMERCIALS%20PVT%20LTD&am={{total}}&cu=INR">
</div>
</div>

<div style="margin-top:40px;text-align:right">
<div style="border-top:1px solid black;width:200px;margin-left:auto;padding-top:5px">
Authorised Signatory
</div>
</div>

<br>
<button onclick="window.print()">Print</button>
<a href="{{whatsapp_link}}" target="_blank">
<button>Send via WhatsApp</button>
</a>

{% endif %}

</div>
</div>
</body>
</html>
"""

import os

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)