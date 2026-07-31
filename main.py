from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import StreamingResponse
from pypdf import PdfWriter
from io import BytesIO

app = FastAPI(
    title="PDF Tools API",
    version="1.0.0",
    description="Free PDF API"
)

@app.get("/")
def home():
    return {
        "status": "online",
        "message": "PDF API Running"
    }

@app.post("/merge-pdf")
async def merge_pdf(files: list[UploadFile] = File(...)):
    if len(files) < 2:
        raise HTTPException(
            status_code=400,
            detail="Upload at least 2 PDF files."
        )

    writer = PdfWriter()

    for file in files:
        if not file.filename.lower().endswith(".pdf"):
            raise HTTPException(
                status_code=400,
                detail=f"{file.filename} is not a PDF."
            )

        data = await file.read()
        pdf = BytesIO(data)

        try:
            writer.append(pdf)
        except Exception:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid PDF: {file.filename}"
            )

    output = BytesIO()
    writer.write(output)
    writer.close()

    output.seek(0)

    return StreamingResponse(
        output,
        media_type="application/pdf",
        headers={
            "Content-Disposition": "attachment; filename=merged.pdf"
        }
      )
