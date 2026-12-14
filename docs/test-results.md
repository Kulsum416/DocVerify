# DocVerify – Testing and Results

## 1. Testing Objective

The purpose of testing was to check whether DocVerify correctly identifies original, modified, invalid and oversized PDF files.

## 2. Test Cases

| Test Case | Input | Expected Result | Actual Result | Status |
|---|---|---|---|---|
| Original PDF verification | Registered original PDF | Verified | Verified | Pass |
| Modified PDF verification | PDF modified after registration | Integrity Mismatch | Integrity Mismatch | Pass |
| Invalid file validation | Text file renamed as PDF | Rejected | Rejected | Pass |
| Corrupted PDF validation | PDF with invalid internal structure | Rejected | Rejected | Pass |
| File size validation | PDF larger than 5 MB | Rejected | Rejected | Pass |

## 3. Observations

- The original registered PDF was successfully verified.
- Changes made to the registered PDF resulted in an integrity mismatch.
- Invalid and corrupted PDF files were rejected during validation.
- Files exceeding the configured 5 MB upload limit were rejected.

## 4. Result

The test results demonstrate that DocVerify can verify file integrity using SHA-256 hash comparison and reject unsupported or invalid uploads.

## 5. Screenshots

Application screenshots demonstrating registration, QR generation, successful verification and integrity mismatch are available in the `screenshots` folder.
