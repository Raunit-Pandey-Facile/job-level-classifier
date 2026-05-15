import os
import tempfile
import pandas as pd
import streamlit as st
from concurrent.futures import ThreadPoolExecutor, as_completed

from classifier import classify_entity
from search_engine import search_duckduckgo
from utils import extract_query
from cache_manager import load_cache, save_cache

st.set_page_config(page_title="Job Level Classifier", layout="wide")

st.title("Job Level Classifier")

cache = load_cache()

uploaded = st.file_uploader("Upload Excel/CSV", type=["xlsx", "csv"])

if uploaded:

    if uploaded.name.endswith("csv"):
        df = pd.read_csv(uploaded, dtype=str)
    else:
        df = pd.read_excel(uploaded, dtype=str)

    df = df.fillna("")

    st.write("Detected Columns")
    st.write(df.columns.tolist())

    name_col = st.selectbox("Select Name Column", df.columns)
    prompt_col = st.selectbox("Select Final Prompt Column", df.columns)

    if st.button("Start Classification"):

        progress_bar = st.progress(0)
        status_text = st.empty()
        metrics_text = st.empty()

        results = []
        total_rows = len(df)

        def process_row(row):

            name = str(row[name_col]).strip()
            prompt = str(row[prompt_col]).strip()

            query = extract_query(prompt)
            cache_key = query.lower().strip()

            if cache_key in cache:
                cached = cache[cache_key]

                return {
                    "Name": name,
                    "Final Prompt": prompt,
                    "Extracted Query": query,
                    "Extracted Entity": cached.get("entity", ""),
                    "Classified Level": cached.get("level", "Individual Contributor"),
                    "Confidence": cached.get("confidence", 90),
                    "Classification Source": "Cache",
                    "Reasoning": cached.get("reasoning", "Loaded from cache")
                }

            search_result = search_duckduckgo(query)

            entity = search_result.get("entity", query)
            snippet = search_result.get("snippet", "")

            classification = classify_entity(entity, snippet)

            cache[cache_key] = {
                "entity": entity,
                "level": classification["level"],
                "confidence": classification["confidence"],
                "reasoning": classification["reasoning"]
            }

            return {
                "Name": name,
                "Final Prompt": prompt,
                "Extracted Query": query,
                "Extracted Entity": entity,
                "Classified Level": classification["level"],
                "Confidence": classification["confidence"],
                "Classification Source": classification["source"],
                "Reasoning": classification["reasoning"]
            }

        with ThreadPoolExecutor(max_workers=10) as executor:

            futures = [executor.submit(process_row, row) for _, row in df.iterrows()]

            for idx, future in enumerate(as_completed(futures)):

                try:
                    result = future.result()
                    results.append(result)

                except Exception as e:
                    results.append({
                        "Name": "",
                        "Final Prompt": "",
                        "Extracted Query": "",
                        "Extracted Entity": "",
                        "Classified Level": "Individual Contributor",
                        "Confidence": 0,
                        "Classification Source": "Error",
                        "Reasoning": str(e)
                    })

                completed = idx + 1
                pending = total_rows - completed
                progress = completed / total_rows

                progress_bar.progress(progress)

                status_text.write(
                    f"Processing Running... {completed:,}/{total_rows:,} Completed"
                )

                metrics_text.info(
                    f"Completed: {completed:,} | Pending: {pending:,} | Progress: {round(progress * 100, 2)}%"
                )

                if idx % 100 == 0:
                    save_cache(cache)

        save_cache(cache)

        output_df = pd.DataFrame(results)

        output_path = os.path.join(
            tempfile.gettempdir(),
            "job_level_output.xlsx"
        )

        output_df.to_excel(output_path, index=False)

        st.success("Classification Completed")

        with open(output_path, "rb") as f:
            st.download_button(
                label="Download Output File",
                data=f,
                file_name="job_level_output.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
