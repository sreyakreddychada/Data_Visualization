import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import seaborn as sns
import matplotlib.pyplot as plt

st.set_page_config(page_title="Universal Data Visualizer", layout="wide")

st.title("📊 Universal Dataset Visualization Dashboard")
st.markdown("Upload any CSV or Excel dataset and explore it interactively.")

# Upload file
uploaded_file = st.file_uploader(
    "Upload CSV or Excel File",
    type=["csv", "xlsx"]
)

if uploaded_file is not None:

    if uploaded_file.name.endswith(".csv"):
        df = pd.read_csv(uploaded_file)
    else:
        df = pd.read_excel(uploaded_file)

    st.success("Dataset Loaded Successfully!")

    # Sidebar Filters
    st.sidebar.header("Filters")

    # Remove duplicates
    if st.sidebar.checkbox("Remove Duplicates"):
        df = df.drop_duplicates()

    # Missing value handling
    missing_option = st.sidebar.selectbox(
        "Handle Missing Values",
        ["None", "Drop Rows", "Fill Numeric Mean", "Fill Numeric Median"]
    )

    if missing_option == "Drop Rows":
        df = df.dropna()

    elif missing_option == "Fill Numeric Mean":
        numeric_cols = df.select_dtypes(include=np.number).columns
        df[numeric_cols] = df[numeric_cols].fillna(df[numeric_cols].mean())

    elif missing_option == "Fill Numeric Median":
        numeric_cols = df.select_dtypes(include=np.number).columns
        df[numeric_cols] = df[numeric_cols].fillna(df[numeric_cols].median())

    st.subheader("Dataset")
    st.dataframe(df)

    st.write("Rows:", df.shape[0])
    st.write("Columns:", df.shape[1])

    st.subheader("Column Information")

    info = pd.DataFrame({
        "Datatype": df.dtypes,
        "Missing Values": df.isnull().sum(),
        "Unique Values": df.nunique()
    })

    st.dataframe(info)

    st.subheader("Summary Statistics")
    st.dataframe(df.describe(include='all'))

    numeric_cols = df.select_dtypes(include=np.number).columns.tolist()
    categorical_cols = df.select_dtypes(exclude=np.number).columns.tolist()

    # --------------------------------------
    # Data Filters
    # --------------------------------------

    st.sidebar.subheader("Column Filters")

    filtered_df = df.copy()

    for col in categorical_cols:
        options = st.sidebar.multiselect(
            f"{col}",
            df[col].dropna().unique(),
            default=df[col].dropna().unique()
        )
        filtered_df = filtered_df[filtered_df[col].isin(options)]

    for col in numeric_cols:
        min_val = float(df[col].min())
        max_val = float(df[col].max())

        selected = st.sidebar.slider(
            col,
            min_val,
            max_val,
            (min_val, max_val)
        )

        filtered_df = filtered_df[
            (filtered_df[col] >= selected[0]) &
            (filtered_df[col] <= selected[1])
        ]

    st.subheader("Filtered Dataset")
    st.dataframe(filtered_df)

    # --------------------------------------
    # Visualization Section
    # --------------------------------------

    st.header("Visualizations")

    chart = st.selectbox(
        "Select Chart",
        [
            "Histogram",
            "Box Plot",
            "Scatter Plot",
            "Line Chart",
            "Bar Chart",
            "Pie Chart",
            "Violin Plot",
            "Area Chart",
            "Density Plot",
            "Correlation Heatmap",
            "Pair Plot"
        ]
    )

    if chart == "Histogram":
        x = st.selectbox("Column", numeric_cols)
        fig = px.histogram(filtered_df, x=x)
        st.plotly_chart(fig, use_container_width=True)

    elif chart == "Box Plot":
        x = st.selectbox("X", categorical_cols + ["None"])
        y = st.selectbox("Y", numeric_cols)

        if x == "None":
            fig = px.box(filtered_df, y=y)
        else:
            fig = px.box(filtered_df, x=x, y=y)

        st.plotly_chart(fig, use_container_width=True)

    elif chart == "Scatter Plot":
        x = st.selectbox("X-axis", numeric_cols)
        y = st.selectbox("Y-axis", numeric_cols)

        color = st.selectbox(
            "Color",
            ["None"] + list(filtered_df.columns)
        )

        if color == "None":
            fig = px.scatter(filtered_df, x=x, y=y)

        else:
            fig = px.scatter(filtered_df, x=x, y=y, color=color)

        st.plotly_chart(fig, use_container_width=True)

    elif chart == "Line Chart":
        x = st.selectbox("X-axis", filtered_df.columns)
        y = st.selectbox("Y-axis", numeric_cols)

        fig = px.line(filtered_df, x=x, y=y)

        st.plotly_chart(fig, use_container_width=True)

    elif chart == "Bar Chart":
        x = st.selectbox("Category", filtered_df.columns)
        y = st.selectbox("Value", numeric_cols)

        fig = px.bar(filtered_df, x=x, y=y)

        st.plotly_chart(fig, use_container_width=True)

    elif chart == "Pie Chart":
        names = st.selectbox("Category", filtered_df.columns)
        values = st.selectbox("Values", numeric_cols)

        fig = px.pie(filtered_df, names=names, values=values)

        st.plotly_chart(fig, use_container_width=True)

    elif chart == "Violin Plot":
        x = st.selectbox("Category", categorical_cols)
        y = st.selectbox("Numeric", numeric_cols)

        fig = px.violin(filtered_df, x=x, y=y, box=True)

        st.plotly_chart(fig, use_container_width=True)

    elif chart == "Area Chart":
        x = st.selectbox("X-axis", filtered_df.columns)
        y = st.selectbox("Y-axis", numeric_cols)

        fig = px.area(filtered_df, x=x, y=y)

        st.plotly_chart(fig, use_container_width=True)

    elif chart == "Density Plot":
        x = st.selectbox("Numeric Column", numeric_cols)

        fig = px.histogram(
            filtered_df,
            x=x,
            marginal="box",
            histnorm="probability density"
        )

        st.plotly_chart(fig, use_container_width=True)

    elif chart == "Correlation Heatmap":

        corr = filtered_df[numeric_cols].corr()

        fig, ax = plt.subplots(figsize=(10,8))
        sns.heatmap(
            corr,
            annot=True,
            cmap="coolwarm",
            ax=ax
        )

        st.pyplot(fig)

    elif chart == "Pair Plot":

        st.write("Generating Pair Plot...")

        fig = sns.pairplot(filtered_df[numeric_cols])

        st.pyplot(fig)

    # --------------------------------------
    # Missing Values
    # --------------------------------------

    st.header("Missing Value Analysis")

    missing = pd.DataFrame({
        "Column": df.columns,
        "Missing": df.isnull().sum()
    })

    fig = px.bar(
        missing,
        x="Column",
        y="Missing",
        color="Missing"
    )

    st.plotly_chart(fig, use_container_width=True)

    # --------------------------------------
    # Correlation Matrix
    # --------------------------------------

    st.header("Correlation Matrix")

    corr = filtered_df[numeric_cols].corr()

    fig = px.imshow(
        corr,
        text_auto=True,
        color_continuous_scale="RdBu_r"
    )

    st.plotly_chart(fig, use_container_width=True)

    # --------------------------------------
    # Download Filtered Data
    # --------------------------------------

    csv = filtered_df.to_csv(index=False).encode()

    st.download_button(
        "Download Filtered Dataset",
        csv,
        "filtered_dataset.csv",
        "text/csv"
    )

else:
    st.info("Upload a dataset to begin.")
    