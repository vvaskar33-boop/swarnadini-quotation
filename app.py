# SWARNADINI COMMERCIALS PVT LTD – FINAL STABLE QUOTATION SYSTEM (PROFESSIONAL VERSION)
# Replace entire app.py with this file

from flask import Flask, request, render_template_string
import datetime, urllib.parse, os
from num2words import num2words

app = Flask(__name__)

GST_RATE = 0.18

TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Quotation</title>

<style>
body{font-family:Arial;background:#eef2f7;margin:0;padding:20px}
.container{background:white;max-width:950px;margin:auto;padding:25px;box-shadow:0 6px 20px rgba(0,0,0,0.1);position:relative}

.watermark{position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);opacity:0.05;width:650px;z-index:0}
.content{position:relative;z-index:2}

.header{display:flex;justify-content:space-between;align-items:center;border-bottom:2px solid #0b3d91;padding-bottom:10px;margin-bottom:10px}
.logo{height:95px}
.company{text-align:right}
.company-name{font-size:22px;font-weight:bold;color:#0b3d91}

.right{text-align:right}

input,textarea{width:100%;padding:6px;font-size:13px;box-sizing:border-box}

button{padding:8px 12px;background:#0b3d91;color:white;border:none;margin-top:10px;cursor:pointer}

table{width:100%;border-collapse:collapse;margin-top:15px}
th,td{border:1px solid #333;padding:6px;font-size:13px;text-align:center}
th{background:#0b3d91;color:white}

.totals{width:45%;margin-left:auto}

.customer-box{border:1px solid #333;padding:10px;margin-top:10px}

@media print{
.form-section,button{display:none}
body{background:white}
.container{box-shadow:none}
}
</style>

<script>

function addRow(){
let table=document.getElementById('itemTable');
let row=table.insertRow(-1);
row.innerHTML=`
<td></td>
<td><input name="itemname[]"></td>
<td><input name="desc[]"></td>
<td><input name="qty[]" type="number"></td>
<td><input name="unit[]"></td>
<td><input name="rate[]" type="number" step="0.01" oninput="calculateGST(this)"></td>
<td class="gstBox">0</td>
<td><button type="button" onclick="deleteRow(this)">X</button></td>`;
updateSerial();
}

function deleteRow(btn){btn.closest('tr').remove();updateSerial();}

function updateSerial(){
let rows=document.querySelectorAll('#itemTable tr');
for(let i=1;i<rows.length;i++){rows[i].cells[0].innerText=i;}
}

function calculateGST(input){
let row=input.parentNode.parentNode;
let rate=parseFloat(input.value) || 0;
let gst=(rate*1.18).toFixed(2);
row.querySelector('.gstBox').innerText=gst;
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

<div class="company">
<div class="company-name">SWARNADINI COMMERCIALS PVT LTD</div>
KHANDAPADA, BHUBANESWAR<br>
GSTIN: 21ABKCS5586K1ZU<br>
Contact: 9861094322<br>
Email: support@swarnadini.com
</div>

</div>

{% if not generated %}

<div class="form-section">
<form method="POST">

<h3>Customer Information</h3>
Name<input name="customer" required>
Company<input name="company">
Address<input name="address">
Mobile<input name="contact" required>
Email<input name="email">
GSTIN<input name="gstn">

<h3>Items</h3>

<table id="itemTable">
<tr>
<th>SL</th>
<th>Item</th>
<th>Description</th>
<th>Qty</th>
<th>UOM</th>
<th>Rate</th>
<th>Rate + GST</th>
<th>Action</th>
</tr>

<tr>
<td>1</td>
<td><input name="itemname[]"></td>
<td><input name="desc[]"></td>
<td><input name="qty[]" type="number"></td>
<td><input name="unit[]"></td>
<td><input name="rate[]" type="number" step="0.01" oninput="calculateGST(this)"></td>
<td class="gstBox">0</td>
<td></td>
</tr>

</table>

<button type="button" onclick="addRow()">Add Item</button>

<h3>Charges</h3>
Freight (Optional)<input name="freight" type="number" step="0.01">

<h3>Terms & Conditions</h3>
<textarea name="terms" style="height:80px"></textarea>

<br>
<button type="submit">Generate Quotation</button>

</form>
</div>

{% endif %}

{% if generated %}

<div class="right">
<b>Quotation No:</b> {{quote_no}}<br>
<b>Date:</b> {{date}}
</div>

<h3>Customer Details</h3>
<div class="customer-box">
<b>Name:</b> {{customer}}<br>
<b>Company:</b> {{company}}<br>
<b>Address:</b> {{address}}<br>
<b>Mobile:</b> {{contact}}
</div>

<table>
<tr>
<th>SL</th>
<th>Item</th>
<th>Description</th>
<th>Qty</th>
<th>UOM</th>
<th>Rate</th>
<th>Rate + GST</th>
<th>Amount</th>
</tr>

{% for i in items %}
<tr>
<td>{{loop.index}}</td>
<td>{{i[0]}}</td>
<td>{{i[1]}}</td>
<td>{{i[2]}}</td>
<td>{{i[3]}}</td>
<td>{{i[4]}}</td>
<td>{{i[6]}}</td>
<td>{{i[5]}}</td>
</tr>
{% endfor %}

</table>

<div style="display:flex;margin-top:20px">

<div style="width:55%;text-align:left">
<h4>Terms & Conditions</h4>
{{terms}}
</div>

<div class="totals">
<table>
<tr>
<td><b>Total Quantity</b></td>
<td><b>{% for u,v in uom_totals.items() %} {{v}} {{u}} {% endfor %}</b></td>
</tr>
<tr><td>Subtotal</td><td>{{subtotal}}</td></tr>
<tr><td>GST 18%</td><td>{{gst}}</td></tr>
<tr><td>Freight</td><td>{{freight}}</td></tr>
<tr><td><b>Total</b></td><td><b>{{total}}</b></td></tr>
</table>
</div>

</div>

<br>
<b>Amount in Words:</b> {{amount_words}}

<h3>Payment Details</h3>

<div style="display:flex;justify-content:space-between;align-items:center">

<div>
Bank: ICICI Bank<br>
Account: 028405501052<br>
IFSC: ICIC0000284<br>
UPI: eazypay.589995080@icici
</div>

<div class="right">
<img src="https://api.qrserver.com/v1/create-qr-code/?size=150x150&data=upi://pay?pa=eazypay.589995080@icici&pn=SWARNADINI%20COMMERCIALS%20PVT%20LTD&cu=INR">
</div>

</div>

<div style="margin-top:40px;text-align:right">
<div style="border-top:1px solid black;width:200px;margin-left:auto">
Authorised Signatory<br>
Company Seal
</div>
</div>

<button onclick="window.print()">Print</button>
<a href="{{whatsapp}}" target="_blank"><button>Send WhatsApp</button></a>

{% endif %}

</div>
</div>
</body>
</html>
"""

@app.route('/', methods=['GET','POST'])
def home():

    generated=False
    items=[]
    subtotal=0
    uom_totals={}

    quote_no="SW-"+datetime.datetime.now().strftime("%H%M%S")
    date=datetime.date.today()

    if request.method=='POST':

        generated=True

        customer=request.form['customer']
        company=request.form['company']
        address=request.form['address']
        contact=request.form['contact']
        freight=float(request.form.get('freight') or 0)
        terms=request.form.get('terms')

        item=request.form.getlist('itemname[]')
        desc=request.form.getlist('desc[]')
        qty=request.form.getlist('qty[]')
        unit=request.form.getlist('unit[]')
        rate=request.form.getlist('rate[]')

        for i in range(len(item)):
            q=float(qty[i] or 0)
            r=float(rate[i] or 0)
            u=unit[i]

            gst_rate=r*(1+GST_RATE)
            amt=q*r

            subtotal+=amt

            if u not in uom_totals:
                uom_totals[u]=0

            uom_totals[u]+=q

            items.append([item[i],desc[i],q,u,r,amt,round(gst_rate,2)])

        subtotal=round(subtotal,2)
        gst=round(subtotal*GST_RATE,2)
        total=round(subtotal+gst+freight,2)

        amount_words=num2words(total,lang='en_IN').title()+" Rupees Only"

        msg=(f"Quotation Details - Swarnadini Commercials Pvt Ltd\n"
             f"Quotation No: {quote_no}\n"
             f"Customer: {customer}\n"
             f"Total Amount: ₹{total}\n"
             f"Payment UPI: eazypay.589995080@icici\n"
             f"For any clarification please contact: 9861094322\n"
             f"Thank you for your business.")

        whatsapp="https://wa.me/91"+contact+"?text="+urllib.parse.quote(msg)

        return render_template_string(TEMPLATE,generated=generated,items=items,subtotal=subtotal,gst=gst,freight=freight,total=total,customer=customer,company=company,address=address,contact=contact,quote_no=quote_no,date=date,whatsapp=whatsapp,terms=terms,uom_totals=uom_totals,amount_words=amount_words)

    return render_template_string(TEMPLATE,generated=generated,quote_no=quote_no,date=date)

if __name__=='__main__':
    port=int(os.environ.get("PORT",10000))
    app.run(host="0.0.0.0",port=port)
