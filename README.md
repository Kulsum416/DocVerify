# DocVerify
### A QR-Based Document Authenticity and Integrity Verification System

## Project Overview
DocVerify is a web-based application developed using Python and Flask to check the integrity of PDF documents using SHA-256 cryptographic hashing.

An administrator can register PDF documents and generate QR-based verification links. A recipient can open the verification link, upload a PDF, and check whether it matches the originally registered document.

## Key Features
- Admin login and authentication.
- PDF document registration.
- SHA-256 hash generation.
- Unique document ID generation.
- QR-code-based verification links.
- PDF file and structural validation.
- Modified document detection.
- Verification history with search and filters.
- Dashboard statistics and verification analytics.
- CSRF protection.
- Maximum upload size of 5 MB.

## Technologies Used
- **Backend:** Python, Flask
- **Frontend:** HTML, CSS, Bootstrap, JavaScript
- **Database:** SQLite
- **Integrity verification:** SHA-256
- **QR generation:** qrcode, Pillow
- **Authentication:** Werkzeug password hashing
- **CSRF protection:** Flask-WTF
- **PDF validation:** pypdf
- **Charts:** Chart.js

## How It Works
1. The administrator logs into the application.
2. The administrator registers a PDF with its title and issuer.
3. The application validates the PDF and calculates its SHA-256 hash.
4. A unique document ID and QR verification link are generated.
5. The recipient opens the verification link and uploads the PDF.
6. The application validates the uploaded file and calculates its hash.
7. The uploaded hash is compared with the registered hash.
8. The application displays either Verified or Integrity Mismatch.
9. The verification result is stored in the history.

## Project Structure
```text
DocVerify/
├── app.py
├── database.py
├── requirements.txt
├── README.md
├── .env.example
├── .gitignore
├── run_docverify.bat
├── templates/
└── static/
```

## Installation

### 1. Clone the repository
```bash
git clone https://github.com/Kulsum416/DocVerify.git
cd DocVerify
```

### 2. Create and activate a virtual environment
```bash
python -m venv venv
```
Windows PowerShell:
```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure environment variables
Create a `.env` file in the project root using `.env.example` as a reference. Set your own secret key, administrator username, and strong password.

Generate a secret key using:
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Never upload your actual `.env` file to GitHub.

### 5. Create the QR directory
```powershell
New-Item -ItemType Directory -Force generated_qr
```

### 6. Start the application
```bash
python app.py
```

Open `http://127.0.0.1:5000/login` in your browser.

## Security Mechanisms
- SHA-256 hashing for document integrity checking.
- Password hashing for administrator credentials.
- CSRF protection for form submissions.
- HttpOnly and SameSite session cookie settings.
- Generated storage filenames.
- PDF extension, signature, and structural validation.
- 5 MB upload-size restriction.
- Parameterized SQL queries.

## Testing Performed
- Original registered PDF: Verified.
- Modified PDF: Integrity Mismatch.
- Text file renamed with a PDF extension: Rejected.
- Invalid or corrupted PDF: Rejected.
- Admin-only routes without login: Redirected to login.
- File exceeding 5 MB: Rejected.
- Dashboard statistics and verification history: Tested.

## Sample Documents

The `sample_documents/` folder contains fictional PDF files provided for testing DocVerify's document registration, integrity verification, and file validation features.

| Sample File | Testing Purpose |
|---|---|
| `workshop_certificate.pdf` | Original document verification |
| `modified_workshop_certificate.pdf` | Modified document verification |
| `sample_participation.pdf` | Original participation certificate |
| `TAMPERED SAMPLE PARTICIPATION CERTIFICATE.pdf` | Tampered certificate detection |
| `modified_test.pdf` | Modified PDF testing |
| `corrupted_test.pdf` | Corrupted PDF validation |
| `fake_document.pdf` | Invalid PDF rejection |
| `large_test.pdf` | File size restriction testing (6 MB) |
| `Sample_CS_Bootcamp.pdf` | Sample certificate registration |
| `Sample_Cybersecurity_Certificate.pdf` | Sample certificate registration |

**Note:** These documents contain fictional information and are intended only for academic demonstration and testing.

To use them, open the `sample_documents/` folder in the project directory and select the required PDF through the application.

## Limitations
- QR verification links currently use localhost and are intended for local testing.
- Mobile and public verification require deployment using a publicly accessible HTTPS URL.
- SHA-256 verifies file integrity, not the identity of the document issuer.
- The application does not perform malware scanning.
- Password-protected PDFs are rejected.
- SQLite is used for local database storage.
- Even a visually unchanged PDF can produce a different hash if it is re-saved or re-exported.

## Future Enhancements
- Public HTTPS deployment.
- Mobile QR scanning.
- Digital signature integration.
- Malware scanning.
- Improved database scalability and backup.

## Conclusion
DocVerify demonstrates how cryptographic hashing, PDF validation, QR-based verification, and web application security mechanisms can be combined to detect unauthorized modifications to registered PDF documents.

## Application Screenshots

### 1. Admin Dashboard
The dashboard displays registered documents, verification statistics, recent activity, analytics and security features.

![DocVerify Dashboard](docs/screenshots/dashboard.png)

### 2. Document Registration
The administrator enters document details and uploads the original PDF for registration.

![Document Registration](docs/screenshots/register-document.png)

### 3. QR Code Generation
After registration, DocVerify generates a unique document ID and QR code containing the verification link.

![QR Code Generation](docs/screenshots/qr-code.png)

### 4. Successful Document Verification
When the uploaded PDF matches the registered original, the system displays a Verified result.

![Successful Verification](docs/screenshots/verification-success.png)

### 5. Integrity Mismatch Detection
When a modified PDF is uploaded, the system detects the difference through SHA-256 hash comparison.

![Integrity Mismatch](docs/screenshots/integrity-mismatch.png)

## Project Documentation

Additional project documentation is available below:

- [System Architecture and Design](docs/architecture.md)
- [Testing and Results](docs/test-results.md)

## Team Contributions

**Member 1:** Developed the DocVerify application, including frontend design, Flask backend, database integration, SHA-256 hashing, QR code generation, document verification and testing. This implementation was selected as the final version.

**Member 2:** Independently developed an alternative implementation of DocVerify and participated in reviewing and comparing the implementations before finalizing the project version.
