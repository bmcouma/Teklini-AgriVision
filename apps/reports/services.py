import csv
from io import BytesIO, StringIO

from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas


def session_csv(session):
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(["track_id", "class_name", "confidence", "frame_index"])
    writer.writerows(session.detections.values_list("track_id", "class_name", "confidence", "frame_index"))
    return output.getvalue()


def session_pdf(session):
    output = BytesIO()
    document = canvas.Canvas(output, pagesize=letter)
    document.setTitle("Teklini AgriVision monitoring report")
    document.drawString(72, 740, "TEKLINI AGRIVISION")
    document.drawString(72, 720, f"Monitoring session: {session.id}")
    document.drawString(72, 700, f"Batch: {session.crop_batch.name}")
    document.drawString(72, 680, f"Status: {session.get_status_display()}")
    document.drawString(72, 660, f"Detections: {session.detections.count()}")
    document.drawString(72, 640, f"Predictions: {session.predictions.count()}")
    document.save()
    output.seek(0)
    return output
