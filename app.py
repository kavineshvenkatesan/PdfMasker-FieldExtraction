import logging

import streamlit as st

from extractor import extract_fields, to_excel, to_json
from masker import mask_pdf

logging.basicConfig(filename="app.log", level=logging.INFO,
                    format="%(asctime)s %(levelname)s %(name)s: %(message)s")

st.set_page_config(page_title="KAVINESH AI PDF Masking and Extraction")
st.title("KAVINESH AI PDF Masking and Extraction")
operation = st.radio("Choose operation", ["Mask PDF", "Extract PDF Fields"])
uploaded = st.file_uploader("Upload a PDF", type="pdf")
instruction = st.text_area(
    "What should be masked?" if operation == "Mask PDF"
    else "Which fields should be extracted?")

current = (operation, uploaded.file_id if uploaded else None, instruction)

if st.button("Run", disabled=not (uploaded and instruction.strip())):
    st.session_state.pop("result", None)
    try:
        with st.spinner("Processing..."):
            run = mask_pdf if operation == "Mask PDF" else extract_fields
            st.session_state.result = run(uploaded.getvalue(), instruction)
            st.session_state.inputs = current
    except Exception as error:
        logging.exception("Processing failed")
        st.error(f"Could not process the PDF: {error}")

# Show results only if they match what is on screen now
if "result" in st.session_state and st.session_state.inputs == current:
    result = st.session_state.result

    if operation == "Mask PDF":
        st.subheader("Masked fields and pages")
        if result["masked"]:
            st.table([{"Field": k, "Pages": ", ".join(map(str, v))}
                      for k, v in result["masked"].items()])
        else:
            st.info("Nothing was masked.")
        st.write("**Fields not found:**", ", ".join(result["not_found"]) or "None")

        if result["verified"]:
            st.success("Verification passed")
            st.download_button("Download masked PDF", result["pdf"],
                               "masked.pdf", "application/pdf")
        else:
            problems = result["leaked"] + result["not_located"]
            st.error("Verification failed for: " + ", ".join(problems) +
                     ". Download is blocked.")
    else:
        st.dataframe(result)
        st.json(to_json(result))
        st.download_button("Download JSON", to_json(result),
                           "fields.json", "application/json")
        st.download_button(
            "Download Excel", to_excel(result), "fields.xlsx",
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")