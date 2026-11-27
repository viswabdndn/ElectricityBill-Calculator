from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs


def calculate_bill(units):
    if units <= 100:
        return 0
    if units <= 200:
        return (units - 100) * 2.50
    if units <= 300:
        return (100 * 2.50) + (units - 200) * 4.00
    return (100 * 2.50) + (100 * 4.00) + (units - 300) * 6.00


def make_page(name="", consumer="", units="", error="", bill=None):
    result = "<p>Your estimated bill will appear here after you enter your details.</p>"
    if bill is not None:
        result = f"""
            <div class="detail"><span>Name:</span><strong>{escape(name)}</strong></div>
            <div class="detail"><span>Consumer Number:</span><strong>{escape(consumer)}</strong></div>
            <div class="detail"><span>Units Used:</span><strong>{escape(units)} units</strong></div>
            <div class="amount">
                <span>Estimated Bill</span>
                <strong>Rs.<br>{bill:.2f}</strong>
            </div>
            <button class="print-button" type="button" onclick="window.print()">Print Bill</button>
        """

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Electricity Bill Calculator</title>
    <style>
        * {{ box-sizing: border-box; }}
        body {{ margin: 0; background: #f1f7f3; color: #20352a; font-family: Arial, sans-serif; }}
        main {{ max-width: 1120px; margin: 30px auto; padding: 0 20px; }}
        header, section {{ padding: 28px; background: white; border: 1px solid #dce9e0; border-radius: 10px; }}
        header {{ margin-bottom: 18px; text-align: center; background: #18794e; color: white; }}
        header h1 {{ margin: 0 0 8px; }}
        header p {{ margin: 0; }}
        .columns {{ display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }}
        .columns section {{ min-height: 390px; }}
        label {{ display: block; margin: 16px 0 8px; font-weight: bold; }}
        input {{ width: 100%; height: 50px; padding: 12px; border: 1px solid #cbd9d0; border-radius: 7px; font-size: 16px; }}
        input:focus {{ border: 2px solid #f59e0b; outline: none; }}
        button {{ width: 100%; margin-top: 20px; padding: 14px; border: 0; border-radius: 7px; background: #18794e; color: white; font-size: 16px; cursor: pointer; }}
        button:hover {{ background: #12643f; }}
        .error {{ color: #b42318; }}
        .detail {{ display: flex; justify-content: space-between; gap: 12px; padding: 12px 0; border-bottom: 1px solid #e4ede7; }}
        .detail strong {{ text-align: right; overflow-wrap: anywhere; }}
        .amount {{ margin-top: 22px; padding: 18px; border-radius: 8px; background: #eaf6ef; color: #18794e; text-align: center; }}
        .amount span, .amount strong {{ display: block; }}
        .amount strong {{ margin-top: 8px; font-size: 32px; line-height: 1.15; }}
        .print-button {{ margin-top: 18px; }}
        .tariff {{ margin-top: 18px; }}
        table {{ width: 100%; border-collapse: collapse; }}
        th, td {{ padding: 11px; border: 1px solid #dce9e0; text-align: left; }}
        th {{ background: #eaf6ef; }}
        .note {{ color: #66776c; font-size: 13px; }}
        @media (max-width: 700px) {{ main {{ margin: 18px auto; padding: 0 12px; }} .columns {{ grid-template-columns: 1fr; }} }}
        @media print {{
            body {{ background: white; }}
            header, .form-section, .tariff, .print-button {{ display: none; }}
            main {{ margin: 0; padding: 0; }}
            .columns {{ display: block; }}
            .columns section {{ border: 0; }}
        }}
    </style>
</head>
<body>
<main>
    <header>
        <h1>Electricity Bill Calculator</h1>
        <p>A simple school project powered by Python</p>
    </header>
    <div class="columns">
        <section class="form-section">
            <h2>Enter Details</h2>
            <form action="/calculate" method="post">
                <label for="name">Name</label>
                <input id="name" name="name" placeholder="Enter your name" value="{escape(name)}" required>
                <label for="consumer">Consumer Number</label>
                <input id="consumer" name="consumer" placeholder="Enter consumer number" value="{escape(consumer)}" required>
                <label for="units">Units Used (kWh)</label>
                <input id="units" name="units" type="number" min="0" max="100000" step="1" placeholder="Enter units" value="{escape(units)}" required>
                <button type="submit">Calculate Bill</button>
            </form>
            <p class="error">{escape(error)}</p>
        </section>
        <section>
            <h2>Bill Details</h2>
            {result}
        </section>
    </div>
    <section class="tariff">
        <h2>Sample Tariff Rates</h2>
        <table>
            <tr><th>Units Used</th><th>Rate</th></tr>
            <tr><td>First 100 units</td><td>Free</td></tr>
            <tr><td>101 to 200 units</td><td>Rs. 2.50 per unit</td></tr>
            <tr><td>201 to 300 units</td><td>Rs. 4.00 per unit</td></tr>
            <tr><td>Above 300 units</td><td>Rs. 6.00 per unit</td></tr>
        </table>
        <p class="note">These are sample rates for learning, not official electricity rates.</p>
    </section>
</main>
</body>
</html>
"""


class BillCalculatorHandler(BaseHTTPRequestHandler):
    def send_page(self, page, status=200):
        page_bytes = page.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(page_bytes)))
        self.end_headers()
        self.wfile.write(page_bytes)

    def do_GET(self):
        if self.path != "/":
            self.send_error(404, "Page not found")
            return
        self.send_page(make_page())

    def do_POST(self):
        if self.path != "/calculate":
            self.send_error(404, "Page not found")
            return

        content_length = int(self.headers.get("Content-Length", 0))
        form_data = self.rfile.read(content_length).decode("utf-8")
        form = parse_qs(form_data)
        name = form.get("name", [""])[0].strip()
        consumer = form.get("consumer", [""])[0].strip()
        units_text = form.get("units", [""])[0].strip()

        if not name or not consumer or not units_text:
            self.send_page(make_page(name, consumer, units_text, "Please fill in all fields."), 400)
            return

        try:
            units = int(units_text)
            if units < 0 or units > 100000:
                raise ValueError
        except ValueError:
            self.send_page(
                make_page(name, consumer, units_text, "Enter a whole number from 0 to 100000."),
                400,
            )
            return

        self.send_page(make_page(name, consumer, units_text, bill=calculate_bill(units)))


if __name__ == "__main__":
    server = HTTPServer(("127.0.0.1", 8000), BillCalculatorHandler)
    print("Website is running at http://localhost:8000")
    print("Keep this window open while using the website. Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nWebsite stopped.")
    finally:
        server.server_close()
