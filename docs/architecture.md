# DocVerify – System Architecture and Design

## 1. System Overview

DocVerify is a web-based document integrity verification system developed using Flask and SQLite. It allows an administrator to register original PDF documents and generate QR codes for verification. A recipient can use the verification link to upload a PDF and check whether it matches the registered original.

## 2. Technologies Used

| Component | Technology | Purpose |
|---|---|---|
| Frontend | HTML, CSS, Bootstrap, JavaScript | User interface |
| Backend | Python, Flask | Application logic and routing |
| Database | SQLite | Stores document details and verification history |
| Hashing | SHA-256 | Generates document fingerprints |
| QR Generation | qrcode and Pillow | Generates verification QR codes |
| PDF Validation | pypdf | Checks PDF structure |
| Authentication | Werkzeug | Password hashing |
| CSRF Protection | Flask-WTF | Protects form submissions |

## 3. System Architecture

The application follows a client-server architecture.

1. The administrator accesses the Flask web application and logs in.
2. The administrator registers an original PDF with its title and issuer.
3. The application validates the PDF and calculates its SHA-256 hash.
4. The document details and hash are stored in the SQLite database.
5. A QR code is generated containing the document verification URL.
6. A recipient opens the public verification page and uploads a PDF.
7. The application validates the uploaded PDF and calculates its SHA-256 hash.
8. The uploaded hash is compared with the registered hash.
9. The result is displayed and stored in verification history.

## 4. Document Registration Workflow

- Administrator logs in.
- Enters document title and issuer.
- Uploads the original PDF.
- The application checks the file extension, PDF signature, structure and size.
- SHA-256 generates a unique hash for the file contents.
- A document ID is generated using UUID.
- Document details and hash are stored in SQLite.
- A QR code is generated using the verification URL.

## 5. Document Verification Workflow

- Recipient opens the QR verification link.
- The registered document details are displayed.
- Recipient uploads the PDF for verification.
- The application validates the uploaded file.
- SHA-256 calculates the uploaded file hash.
- The calculated hash is compared with the stored hash.
- Matching hashes produce a Verified result.
- Different hashes produce an Integrity Mismatch result.
- The verification attempt is recorded in the database.

## 6. Algorithms and Core Techniques

### 6.1 SHA-256 Hashing

SHA-256 is a cryptographic hash function that generates a fixed-length 256-bit hash value. DocVerify uses it to create a fingerprint of the registered PDF and the uploaded PDF.

### 6.2 Hash Comparison

The application compares the newly calculated hash with the stored hash. If both values match, the uploaded file is byte-for-byte identical to the registered file. Otherwise, an integrity mismatch is reported.

### 6.3 UUID Generation

UUID is used to generate a unique identifier for each registered document.

### 6.4 PDF Validation

The application checks the PDF extension, file signature and internal structure before processing the file.

### 6.5 QR Code Generation

The QR code contains the document verification URL. Scanning it opens the corresponding verification page.

### 6.6 Password Hashing

Werkzeug password hashing is used to securely store administrator passwords rather than storing them as plain text.

## 7. Database Design

DocVerify uses SQLite with the following main tables:

| Table | Purpose |
|---|---|
| admins | Stores administrator account information |
| documents | Stores registered document details and SHA-256 hashes |
| verification_history | Records document verification attempts and results |

The database supports document registration, retrieval, verification and history tracking.

## 8. Security Mechanisms

- Administrator authentication.
- Password hashing using Werkzeug.
- CSRF protection for forms.
- PDF file validation.
- Maximum upload size of 5 MB.
- HTTP-only session cookies.
- Parameterized SQLite queries.

## 9. Design Limitations

- The current application uses localhost URLs, so QR links are not publicly accessible.
- SHA-256 verifies file integrity but does not independently prove the identity of the issuer.
- Password-protected PDFs are rejected.
- The application does not include malware scanning.
- The current upload limit is 5 MB.
