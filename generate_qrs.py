import qrcode
from clues import TEAM_CLUES
import os
from PIL import Image, ImageDraw, ImageFont

os.makedirs("qr_codes", exist_ok=True)

# Load the Ascend logo
logo_path = "white-logo.png"
try:
    logo = Image.open(logo_path).convert("RGBA")
except Exception as e:
    print(f"Could not load logo from {logo_path}: {e}")
    logo = None

print("Generating Branded QR codes...")

for team_name, clues in TEAM_CLUES.items():
    team_prefix = team_name.split(" ")[1].upper()
    team_folder = f"qr_codes/{team_prefix}"
    os.makedirs(team_folder, exist_ok=True)
    
    for clue_num, clue_data in clues.items():
        qr_data = f"{team_prefix}_{clue_num}"
        
        # Make the QR code
        qr = qrcode.QRCode(
            version=4, # Use a higher version to allow for error correction with logo
            error_correction=qrcode.constants.ERROR_CORRECT_H, # High error correction for logo embedding
            box_size=10,
            border=4,
        )
        qr.add_data(qr_data)
        qr.make(fit=True)
        img_qr = qr.make_image(fill_color="black", back_color="white").convert('RGB')
        
        # Add Logo to center if available
        if logo:
            qr_w, qr_h = img_qr.size
            # Calculate logo size (approx 20-25% of QR code)
            logo_size = int(qr_w / 4)
            logo_resized = logo.resize((logo_size, logo_size), Image.Resampling.LANCZOS)
            
            # Position logo in center
            pos = ((qr_w - logo_size) // 2, (qr_h - logo_size) // 2)
            
            # Create a white background for the logo so it doesn't blend with QR
            logo_bg = Image.new("RGB", (logo_size, logo_size), "white")
            # If logo has alpha channel, paste using it as mask
            if logo_resized.mode == 'RGBA':
                logo_bg.paste(logo_resized, (0, 0), logo_resized)
            else:
                logo_bg.paste(logo_resized, (0, 0))
                
            img_qr.paste(logo_bg, pos)
            
        # Add Text (Team Name and Question Number) below the QR code
        qr_w, qr_h = img_qr.size
        # Create a new image with extra space at bottom for text
        final_img = Image.new('RGB', (qr_w, qr_h + 60), 'white')
        final_img.paste(img_qr, (0, 0))
        
        draw = ImageDraw.Draw(final_img)
        text = f"{team_name.upper()} - CLUE {clue_num}"
        
        # Try to load a default font, otherwise use default
        # Since PIL default font is very small, we'll try to just draw it, but it might be tiny.
        # However, for printing it's legible enough.
        # Note: on MacOS we can try to use Arial
        try:
            font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 24)
        except:
            font = ImageFont.load_default()
            
        # Get text bounding box to center it
        bbox = draw.textbbox((0, 0), text, font=font)
        text_w = bbox[2] - bbox[0]
        text_h = bbox[3] - bbox[1]
        
        text_pos = ((qr_w - text_w) // 2, qr_h + (60 - text_h) // 2 - 10)
        draw.text(text_pos, text, fill="black", font=font)

        # Save the final branded image
        loc_clean = clue_data['location'].replace(' / ', '_').replace(' ', '_').replace("'", "")
        filename = f"{team_folder}/clue_{clue_num}_{loc_clean}.png"
        
        final_img.save(filename)
        print(f"Saved {filename}")

print("Done! You can print these branded QR codes for the physical locations.")
