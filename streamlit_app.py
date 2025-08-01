import streamlit as st
import requests
import os # Import os to access environment variables

# ... (rest of your streamlit_app.py code) ...

# Define the backend URL. It's best practice to use an environment variable
# for this, so you can easily change it between development and deployment.
# For local development, it might be "http://localhost:8000"
# For deployment, it will be the public URL of your deployed backend.
BACKEND_URL = os.getenv("BACKEND_SERVICE_URL", "http://localhost:8000")

# ... (inside your file upload logic) ...

# Replace the hardcoded localhost URL with the BACKEND_URL variable
response = requests.post(
    f"{BACKEND_URL}/upload-pdf", # Use f-string for easy URL construction
    files={"file": open("temp_input.pdf", "rb")}
)

st.set_page_config(page_title="Transformer Sketch Generator")
st.title("\U0001f4c4 Transformer Spec-to-Diagram Generator")

uploaded_file = st.file_uploader("Upload Transformer Specification PDF", type=["pdf"])

if uploaded_file:
    with open("temp_input.pdf", "wb") as f:
        f.write(uploaded_file.read())

    with st.spinner("Uploading and generating sketch..."):
        response = requests.post(
            "http://localhost:8000/upload-pdf",
            files={"file": open("temp_input.pdf", "rb")}
        )

    if response.status_code == 200:
        output_path = "output.jpg"
        with open(output_path, "wb") as f:
            f.write(response.content)

        st.success("Sketch Generated Successfully!")
        st.image(output_path)
        with open(output_path, "rb") as f:
            st.download_button("\U0001f4be Download SVG", data=f, file_name="transformer_sketch.svg")
    else:
        st.error("Failed to process the file. Check backend logs or API key.")

