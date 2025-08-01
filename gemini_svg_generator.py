# --- gemini_svg_generator.py ---
import requests
import uuid
import os
import json
import cairosvg # Import cairosvg for SVG to JPG conversion

OUTPUT_DIR = "static/outputs"
os.makedirs(OUTPUT_DIR, exist_ok=True)
    
def build_gemini_prompt(spec):
    """
    Constructs the prompt for the Gemini model based on transformer specifications,
    aiming for an output similar to the provided image with indicators and a bill of materials.
    """
    return f"""
You are an expert electrical designer and illustrator.

Generate a detailed SVG diagram of an oil-cooled, outdoor transformer using the following specifications:

- Rated Capacity: {spec['rated_capacity_kVA']} kVA
- HV: {spec['hv_voltage']} Delta-connected
- LV: {spec['lv_voltage']} Star-connected
- Vector group: {spec['vector_group']}
- Cooling: {spec['cooling']}
- Includes: Conservator tank, Buchholz relay, radiators, silica gel breather, HV bushings, LV cable box, temperature indicator, earthing terminals.

**Drawing Requirements:**
1.  **Views:** Provide three distinct views: Elevation View (Front View), Side View, and Plan View.
2.  **Component Labeling & Indicators:**
    * For each major component on the diagram, place a **numbered circle indicator** (e.g., ①, ②, ③) directly on or very near the component.
    * **Crucially, ensure these numbered indicators DO NOT OVERLAP any part of the transformer diagram itself.** They should be placed clearly visible but not obstructing the main drawing.
    * **Do NOT include text labels for components directly on the diagram.** Only the numbered indicator should be on the diagram.
3.  **Bill of Materials (BOM) / Legend:**
    * Create a separate section titled "BILL OF MATERIALS" (or "LEGEND") to the **right side of the diagrams**, in a blank area.
    * List each numbered component from the diagram with its corresponding name and a brief description/count if applicable (e.g., "① CONSERVATOR TANK", "② COLD ROLLED STAINLESS STEEL RADIATORS (e.g., 4 banks)").
    * If counts for certain items are available in the 'spec' dictionary (e.g., `spec.get('num_radiators', 'various')`), incorporate them into the BOM.
4.  **Layout & Style:**
    * Use a clean, technical SVG format.
    * Ensure components are proportionally sized based on typical transformer designs for the given kVA and voltage.
    * Maintain standard electrical engineering drawing conventions.
    * Place the main tank centrally for each view. Radiators should be on the sides. Conservator on top. HV bushings on one side (e.g., left/top in elevation/plan), LV cable box on the bottom right (in elevation/side).
    * **Output ONLY the raw SVG code. Do NOT wrap it in markdown fences (```xml or ```).**

**Example BOM Structure to follow (adapt content based on actual components drawn):**
```
<text x="X_POS" y="Y_POS" font-size="14" font-weight="bold">BILL OF MATERIALS</text>
<text x="X_POS" y="Y_POS+20" font-size="12">① CONSERVATOR TANK</text>
<text x="X_POS" y="Y_POS+40" font-size="12">② COLD ROLLED STAINLESS STEEL RADIATORS (e.g., 4 banks)</text>
<text x="X_POS" y="Y_POS+60" font-size="12">③ HIGH VOLTAGE BUSHING (e.g., 3 units)</text>
<text x="X_POS" y="Y_POS+80" font-size="12">④ LOW VOLTAGE TERMINALS (e.g., 4 units)</text>
<text x="X_POS" y="Y_POS+100" font-size="12">⑤ AIR BREATHER (e.g., 1 unit)</text>
<text x="X_POS" y="Y_POS+120" font-size="12">⑥ OIL DRAIN PLUG</text>
<text x="X_POS" y="Y_POS+140" font-size="12">⑦ BUCHHOLZ RELAY</text>
<text x="X_POS" y="Y_POS+160" font-size="12">⑧ TEMPERATURE INDICATOR</text>
<text x="X_POS" y="Y_POS+180" font-size="12">⑨ EARTHING TERMINALS (e.g., 2 units)</text>
<text x="X_POS" y="Y_POS+200" font-size="12">⑩ LV CABLE BOX</text>
```
"""

def generate_transformer_svg(spec, api_key):
    """
    Generates an SVG diagram of a transformer using the Gemini API based on provided specifications,
    and then converts it to a JPG image.

    Args:
        spec (dict): A dictionary containing transformer specifications.
        api_key (str): Your Gemini API key.

    Returns:
        str: The file path to the generated JPG image.

    Raises:
        Exception: If there's an error with the Gemini API call or response, or SVG conversion.
    """
    prompt = build_gemini_prompt(spec)

    url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-05-20:generateContent"
    headers = {"Content-Type": "application/json"}

    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "responseMimeType": "text/plain"
        }
    }

    response = requests.post(f"{url}?key={api_key}", headers=headers, json=payload)
    
    if response.status_code != 200:
        raise Exception(f"Gemini API error: {response.status_code} - {response.text}")

    data = response.json()
    
    if "candidates" not in data or not data["candidates"]:
        print(f"Gemini API response missing 'candidates': {json.dumps(data, indent=2)}")
        raise Exception("Gemini API response missing 'candidates'. Check your API key or prompt.")

    try:
        svg_code = data["candidates"][0]["content"]["parts"][0]["text"]

        # Clean the SVG code by removing markdown fences
        svg_start_tag = "<svg"
        svg_end_tag = "</svg>"

        start_index = svg_code.find(svg_start_tag)
        end_index = svg_code.rfind(svg_end_tag)

        if start_index != -1 and end_index != -1:
            svg_code = svg_code[start_index : end_index + len(svg_end_tag)]
        else:
            if svg_code.startswith("```") and svg_code.endswith("```"):
                svg_code = "\n".join(svg_code.strip().splitlines()[1:-1])
            elif svg_code.startswith("```"):
                svg_code = "\n".join(svg_code.strip().splitlines()[1:])

        # Generate a unique filename for the temporary SVG
        temp_svg_file_id = f"transformer_temp_{uuid.uuid4()}.svg"
        temp_svg_path = os.path.join(OUTPUT_DIR, temp_svg_file_id)
        
        # Save the SVG code to a temporary file
        with open(temp_svg_path, "w") as f:
            f.write(svg_code)
        
        # --- NEW: Convert SVG to JPG ---
        jpg_file_id = f"transformer_{uuid.uuid4()}.jpg"
        output_path = os.path.join(OUTPUT_DIR, jpg_file_id)
        
        # Convert the SVG to JPG
        # You might need to install cairosvg: pip install cairosvg
        # Also, cairosvg depends on cairo, pango, and gdk-pixbuf.
        # On Ubuntu/Debian: sudo apt-get install libcairo2-dev libjpeg-dev libgif-dev libpangocairo-1.0-0 libgdk-pixbuf2.0-dev
        # On macOS with Homebrew: brew install cairo pango gdk-pixbuf
        cairosvg.svg2png(url=temp_svg_path, write_to=output_path, output_width=1500, output_height=1200)
        
        # Remove the temporary SVG file
        os.remove(temp_svg_path)

    except (KeyError, IndexError) as e:
        print(f"Invalid SVG content structure. Full response: {json.dumps(data, indent=2)}")
        raise Exception(f"Invalid SVG content structure: {e}")
    except Exception as e:
        # Catch any errors during SVG to PNG conversion
        raise Exception(f"Error during SVG to JPG conversion: {e}")

    return output_path

