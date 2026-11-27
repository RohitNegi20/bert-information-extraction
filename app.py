import streamlit as st
import pandas as pd
import json

from extractor import extract_information

from modules.document_processor import (
    process_document
)

from modules.highlighter import (
    highlight_entities
)

from modules.relationship_extractor import (
    extract_relationships
)

from modules.resume_extractor import (
    extract_resume_information
)


# -------------------------------------------------
# Page configuration
# -------------------------------------------------

st.set_page_config(
    page_title="Intelligent Document Analyzer",
    page_icon="📄",
    layout="wide"
)

st.title("Intelligent Document Analyzer")

st.caption(
    "Automated Information Extraction using "
    "Fine-Tuned BERT, Regex and spaCy"
)


# -------------------------------------------------
# Sidebar
# -------------------------------------------------

with st.sidebar:

    st.header("Analysis Settings")

    analysis_mode = st.radio(
        "Select analysis mode",
        [
            "General Document",
            "Resume Analysis"
        ]
    )

    enable_relations = st.checkbox(
        "Extract Relationships",
        value=True
    )

    st.divider()

    st.subheader("BERT Model Performance")

    st.metric("Accuracy", "98.29%")
    st.metric("F1 Score", "91.41%")
    st.metric("Precision", "90.78%")
    st.metric("Recall", "92.05%")

    st.caption(
        "Metrics from the original CoNLL-2003 "
        "BERT test evaluation."
    )


# -------------------------------------------------
# Document input
# -------------------------------------------------

st.subheader("Upload or Enter Document")

uploaded_file = st.file_uploader(
    "Upload PDF, DOCX or TXT",
    type=["pdf", "docx", "txt"]
)

default_text = ""

if uploaded_file is not None:

    try:

        default_text = process_document(
            uploaded_file
        )

        if not default_text.strip():

            st.warning(
                "No readable text was found. "
                "Scanned PDFs may require OCR."
            )

        else:

            st.success(
                "Document loaded successfully."
            )

    except Exception as error:

        st.error(
            f"Document processing failed: {error}"
        )

text = st.text_area(
    "Document Text",
    value=default_text,
    height=250
)

st.caption(
    f"Characters: {len(text)} | "
    f"Words: {len(text.split())}"
)


# -------------------------------------------------
# Run information extraction
# -------------------------------------------------

if st.button(
    "Analyze Document",
    type="primary",
    use_container_width=True
):

    if not text.strip():

        st.warning(
            "Please enter text or upload a document."
        )

        st.session_state.pop("results", None)

    else:

        with st.spinner("Analyzing document..."):

            try:

                structured, entities = (
                    extract_information(text)
                )

                relationships = []

                if enable_relations:

                    relationships = (
                        extract_relationships(
                            text,
                            entities
                        )
                    )

                resume_data = None

                if analysis_mode == "Resume Analysis":

                    resume_data = (
                        extract_resume_information(
                            text,
                            structured,
                            entities
                        )
                    )

                st.session_state["results"] = {
                    "text": text,
                    "structured": structured,
                    "entities": entities,
                    "relationships": relationships,
                    "resume": resume_data,
                    "mode": analysis_mode,
                    "relations_enabled": enable_relations
                }

                st.success(
                    "Information extraction completed!"
                )

            except Exception as error:

                st.session_state.pop("results", None)

                st.error(
                    f"Extraction failed: {error}"
                )


# -------------------------------------------------
# Display saved results
# -------------------------------------------------

if "results" in st.session_state:

    results = st.session_state["results"]

    structured = results["structured"]

    entities = results["entities"]

    relationships = results["relationships"]

    resume_data = results["resume"]

    analyzed_text = results["text"]

    if (
        text != analyzed_text
        or analysis_mode != results["mode"]
        or enable_relations != results["relations_enabled"]
    ):

        st.info(
            "Input or settings have changed. "
            "Analyze again to update the results."
        )

    st.divider()

    st.subheader("Document Summary")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Entity Mentions",
        len(entities)
    )

    col2.metric(
        "Unique Values",
        sum(len(v) for v in structured.values())
    )

    col3.metric(
        "Relationships",
        len(relationships)
    )

    col4.metric(
        "BERT Mentions",
        sum(
            entity["Source"] == "BERT"
            for entity in entities
        )
    )

    st.divider()

    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "Highlighted Text",
        "Extracted Entities",
        "Relationships",
        "Analytics",
        "Resume Profile",
        "Structured Data"
    ])


    # ---------------------------------------------
    # Highlighted document
    # ---------------------------------------------

    with tab1:

        st.subheader("Annotated Document")

        highlighted_text = highlight_entities(
            analyzed_text,
            entities
        )

        st.markdown(
            highlighted_text,
            unsafe_allow_html=True
        )


    # ---------------------------------------------
    # Entity table
    # ---------------------------------------------

    with tab2:

        st.subheader("Extracted Entities")

        df = pd.DataFrame(entities)

        if not df.empty:

            entity_types = sorted(
                df["Type"].unique()
            )

            selected_types = st.multiselect(
                "Filter entity categories",
                entity_types,
                default=entity_types
            )

            filtered_df = df[
                df["Type"].isin(selected_types)
            ]

            st.dataframe(
                filtered_df,
                use_container_width=True,
                hide_index=True
            )

            st.download_button(
                label="Download Entities CSV",
                data=filtered_df.to_csv(
                    index=False
                ).encode("utf-8-sig"),
                file_name="extracted_entities.csv",
                mime="text/csv"
            )

        else:

            st.info("No entities detected.")


    # ---------------------------------------------
    # Relationship extraction
    # ---------------------------------------------

    with tab3:

        st.subheader("Extracted Relationships")

        if relationships:

            relation_df = pd.DataFrame(
                relationships
            )

            st.dataframe(
                relation_df,
                use_container_width=True,
                hide_index=True
            )

            st.download_button(
                label="Download Relationships CSV",
                data=relation_df.to_csv(
                    index=False
                ).encode("utf-8-sig"),
                file_name="relationships.csv",
                mime="text/csv"
            )

        else:

            st.info(
                "No supported relationships detected."
            )


    # ---------------------------------------------
    # Entity analytics
    # ---------------------------------------------

    with tab4:

        st.subheader("Entity Distribution")

        if entities:

            entity_df = pd.DataFrame(entities)

            counts = entity_df["Type"].value_counts()

            st.bar_chart(counts)

            st.subheader("Extraction Method")

            source_counts = (
                entity_df["Source"].value_counts()
            )

            st.bar_chart(source_counts)

            bert_confidences = [
                entity["Confidence"]
                for entity in entities
                if entity["Source"] == "BERT"
                and entity["Confidence"] is not None
            ]

            if bert_confidences:

                average_confidence = (
                    sum(bert_confidences)
                    / len(bert_confidences)
                )

                st.metric(
                    "Average BERT Confidence",
                    f"{average_confidence:.2%}"
                )

                st.caption(
                    "Prediction confidence is not "
                    "the same as measured accuracy."
                )

        else:

            st.info("No analytics available.")


    # ---------------------------------------------
    # Resume information
    # ---------------------------------------------

    with tab5:

        st.subheader("Candidate Profile")

        if resume_data is not None:

            st.write(
                "**Candidate Name:**",
                resume_data["Candidate_Name"]
                or "Not detected"
            )

            for field in [
                "Email",
                "Phone",
                "Locations",
                "Organizations",
                "Education",
                "Experience_Mentions",
                "LinkedIn",
                "GitHub"
            ]:

                values = resume_data[field]

                st.write(
                    f"**{field.replace('_', ' ')}:**",
                    ", ".join(values)
                    if values else "Not detected"
                )

            st.subheader("Technical Skills")

            if resume_data["Skills"]:

                st.dataframe(
                    pd.DataFrame({
                        "Detected Skills":
                        resume_data["Skills"]
                    }),
                    hide_index=True,
                    use_container_width=True
                )

            else:

                st.info("No known skills detected.")

            st.download_button(
                label="Download Resume Profile",
                data=json.dumps(
                    resume_data,
                    indent=4,
                    ensure_ascii=False
                ),
                file_name="resume_profile.json",
                mime="application/json"
            )

        else:

            st.info(
                "Select Resume Analysis from "
                "the sidebar and analyze the document."
            )


    # ---------------------------------------------
    # Complete structured output
    # ---------------------------------------------

    with tab6:

        st.subheader("Structured JSON Output")

        complete_output = {
            "entities": structured,
            "entity_details": entities,
            "relationships": relationships,
            "resume": resume_data
        }

        st.json(complete_output)

        st.download_button(
            label="Download Complete JSON",
            data=json.dumps(
                complete_output,
                indent=4,
                ensure_ascii=False
            ),
            file_name="document_analysis.json",
            mime="application/json"
        )