from PIL import Image, ImageDraw
import fitz
import io
import os

def create_image(color, size=(100, 100), text=None):
    img = Image.new('RGB', size, color=color)
    if text:
        d = ImageDraw.Draw(img)
        d.text((10, 10), text, fill=(255, 255, 255))
    
    img_byte_arr = io.BytesIO()
    img.save(img_byte_arr, format='PNG')
    return img_byte_arr.getvalue()

def create_pdf(filename, image_configs):
    """
    image_configs: list of dicts with {color, size, pos, text}
    pos: (x, y)
    """
    doc = fitz.open()
    page = doc.new_page()
    
    for config in image_configs:
        img_bytes = create_image(config['color'], config.get('size', (100, 100)), config.get('text'))
        rect = fitz.Rect(config['pos'][0], config['pos'][1], 
                         config['pos'][0] + config.get('size', (100, 100))[0], 
                         config['pos'][1] + config.get('size', (100, 100))[1])
        page.insert_image(rect, stream=img_bytes)
        
    # Add some text to ensure it's ignored
    page.insert_text((50, 50), "This text should be ignored by the API comparison logic.")
    
    doc.save(filename)
    doc.close()

if __name__ == "__main__":
    os.makedirs("tests/assets", exist_ok=True)
    
    # PDF 1: Base
    create_pdf("tests/assets/v1.pdf", [
        {'color': 'red', 'pos': (100, 100), 'text': 'Original'},
        {'color': 'blue', 'pos': (300, 100), 'text': 'To Move'},
        {'color': 'green', 'pos': (100, 300), 'text': 'To Modify'},
        {'color': 'yellow', 'pos': (300, 300), 'text': 'To Remove'}
    ])
    
    # PDF 2: Modified
    create_pdf("tests/assets/v2.pdf", [
        {'color': 'red', 'pos': (100, 100), 'text': 'Original'}, # Same
        {'color': 'blue', 'pos': (350, 100), 'text': 'Moved'},    # Moved
        {'color': 'cyan', 'pos': (100, 300), 'text': 'Modified'}, # Modified color
        {'color': 'purple', 'pos': (300, 500), 'text': 'Added'}   # Added (yellow removed)
    ])
    
    print("Test PDFs generated in tests/assets/")
