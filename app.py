from flask import Flask, render_template, request, send_file
from datetime import datetime
from io import BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

app = Flask(__name__)   # <-- wajib ada duluan sebelum @app.route

def cek_password_strength(sandi):
    skor = 0
    rekomendasi = []

    if len(sandi) >= 8:
        skor += 1
    else:
        rekomendasi.append("Gunakan minimal 8 karakter.")

    if any(c.isdigit() for c in sandi):
        skor += 1
    else:
        rekomendasi.append("Tambahkan angka.")

    if any(c.isupper() for c in sandi):
        skor += 1
    else:
        rekomendasi.append("Tambahkan huruf kapital.")

    if any(not c.isalnum() for c in sandi):
        skor += 1
    else:
        rekomendasi.append("Tambahkan simbol khusus (@,#,$, dll).")

    if skor <= 1:
        return "Lemah", "Beberapa detik", rekomendasi
    elif skor == 2:
        return "Sedang", "Beberapa menit", rekomendasi
    elif skor == 3:
        return "Kuat", "Beberapa jam", rekomendasi
    else:
        return "Sangat Kuat", "Bertahun-tahun", rekomendasi


@app.route("/", methods=["GET", "POST"])
def index():
    hasil = None
    umur_crack = None
    rekomendasi = []
    if request.method == "POST":
        sandi = request.form.get("sandi")
        tanggal_str = request.form.get("tanggal")

        try:
            tanggal = datetime.strptime(tanggal_str, "%d/%m/%Y")
        except ValueError:
            hasil = "Format tanggal salah. Gunakan d/m/y."
            return render_template("index.html", hasil=hasil)

        hasil, umur_crack, rekomendasi = cek_password_strength(sandi)

    return render_template("index.html", hasil=hasil, umur_crack=umur_crack, rekomendasi=rekomendasi)


# -------------------------------
# 🔹 Route Export PDF
# -------------------------------
@app.route("/download_pdf", methods=["POST"])
def download_pdf():
    sandi = request.form.get("sandi")
    tanggal_str = request.form.get("tanggal")
    hasil = request.form.get("hasil")
    umur_crack = request.form.get("umur_crack")
    rekomendasi = request.form.getlist("rekomendasi")

    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    c.setFont("Helvetica-Bold", 14)
    c.drawString(50, 770, "Laporan Pemeriksaan Password - PERISAI")

    c.setFont("Helvetica", 12)
    c.drawString(50, 740, f"Tanggal Laporan: {datetime.now().strftime('%d/%m/%Y %H:%M')}")
    c.drawString(50, 720, f"Password: {sandi}")
    c.drawString(50, 700, f"Tanggal Dibuat: {tanggal_str}")
    c.drawString(50, 680, f"Hasil: {hasil}")
    c.drawString(50, 660, f"Perkiraan Waktu Crack: {umur_crack}")

    if rekomendasi:
        c.drawString(50, 640, "Rekomendasi:")
        y = 620
        for r in rekomendasi:
            c.drawString(70, y, f"- {r}")
            y -= 20

    c.showPage()
    c.save()
    buffer.seek(0)

    return send_file(
        buffer,
        as_attachment=True,
        download_name="laporan_password.pdf",
        mimetype="application/pdf"
    )



if __name__ == "__main__":
    app.run(debug=True)
