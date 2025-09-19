## 📊 Findings & Reflection

### Key Findings

- **Publications Over Time**
  - Research publications on COVID-19 spiked dramatically in **2020**, corresponding to the outbreak of the pandemic.
  - A steady flow of research continued through 2021 and beyond.

- **Top Journals**
  - Several well-known journals, including *The Lancet*, *BMJ*, and *Nature*, contributed heavily to COVID-19 literature.
  - However, a long tail of smaller journals and preprint servers (e.g., *medRxiv*, *bioRxiv*) also played a major role in disseminating knowledge quickly.

- **Sources**
  - Preprint repositories were critical in the early phase of the pandemic, allowing rapid sharing of results before peer review.
  - This highlights the importance of open science during global emergencies.

- **Frequent Title Words**
  - Word cloud analysis shows dominant terms like *COVID-19*, *SARS-CoV-2*, *pandemic*, *vaccine*, *patients*, and *clinical*.
  - This suggests the literature focused heavily on clinical studies, treatments, and public health responses.

---

### Reflection

- **What worked well**
  - Using **pandas** made it easy to clean and manipulate such a large dataset.
  - **Matplotlib/Seaborn** produced clear and interpretable visualizations.
  - **Streamlit** provided an intuitive way to make the analysis interactive and presentable.

- **Challenges**
  - The raw `metadata.csv` file was very large (~2 GB). Loading and processing it consumed significant RAM (16 GB was just enough).
  - Handling missing data was tricky — many abstracts and some publication dates were incomplete, so careful filtering was required.
  - Performance in Streamlit needed caching to avoid reloading the large dataset on every interaction.

- **Learning Outcomes**
  - Gained practical experience in the **end-to-end data science workflow**: loading, cleaning, analyzing, visualizing, and presenting data.
  - Learned how to optimize performance when working with **large real-world datasets**.
  - Discovered how Streamlit can quickly turn an analysis into a usable **data exploration app**.

---


