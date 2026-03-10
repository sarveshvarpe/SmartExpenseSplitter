import pytesseract
from PIL import Image
import os
import re

class OCRService:
    @staticmethod
    def process_receipt(image_path):
        """
        Extracts details from a receipt image using Tesseract OCR.
        Returns a dictionary with extracted info.
        """
        if not os.path.exists(image_path):
            return None, "Image not found"

        try:
            # Basic text extraction
            img = Image.open(image_path)
            # Preprocessing could be added here (cv2 grayscale, thresholding)
            text = pytesseract.image_to_string(img)
            
            # Simple logic to find total amount using Regex
            # Looks for "Total", "Amount", "Balance Due" followed by a number
            total_amount = None
            tax_amount = None
            vendor_name = None
            
            lines = text.split('\n')
            if len(lines) > 0:
                vendor_name = lines[0].strip() # Assume vendor is the first line

            # Regex to find typical money formats e.g. 1,234.56 or 12.00
            money_regex = r'\b\d{1,3}(?:,\d{3})*(?:\.\d{2})\b'
            
            for line in lines:
                lower_line = line.lower()
                if 'total' in lower_line and 'sub' not in lower_line:
                    matches = re.findall(money_regex, line)
                    if matches:
                        total_amount = float(matches[-1].replace(',', ''))
                
                if 'tax' in lower_line:
                    matches = re.findall(money_regex, line)
                    if matches:
                        tax_amount = float(matches[-1].replace(',', ''))

            return {
                "extracted_text": text,
                "vendor_name": vendor_name,
                "total_amount": total_amount,
                "tax_amount": tax_amount
            }, "Processed successfully"

        except Exception as e:
            return None, f"OCR processing failed: {str(e)}"
