
import pandas as pd
import plotly.express as px


def create_visualization(df, chart_type="auto"):

    """
    Automatically create suitable visualizations from a DataFrame.

    Supported charts:
    - auto
    - bar
    - line
    - pie
    - donut
    - scatter
    - histogram
    """

    # Check whether data is available
    if df is None or df.empty:
        return None

    # Work with a copy
    chart_df = df.copy()

    # Convert numeric-looking columns, including Decimal values
    for column in chart_df.columns:

        converted = pd.to_numeric(
            chart_df[column],
            errors="coerce"
        )

        if converted.notna().any():
            chart_df[column] = converted

    # Identify numeric columns
    numeric_columns = chart_df.select_dtypes(
        include="number"
    ).columns.tolist()

    # Identify categorical columns
    categorical_columns = chart_df.select_dtypes(
        exclude="number"
    ).columns.tolist()

    # Detect date/time columns
    datetime_columns = []

    for column in categorical_columns:

        converted_dates = pd.to_datetime(
            chart_df[column],
            errors="coerce"
        )

        if converted_dates.notna().sum() >= max(
            2, int(len(chart_df) * 0.7)
        ):

            chart_df[column] = converted_dates
            datetime_columns.append(column)

    # Remove detected date columns from categorical columns
    categorical_columns = [
        column
        for column in categorical_columns
        if column not in datetime_columns
    ]

    # ------------------------------------------------
    # AUTOMATIC CHART SELECTION
    # ------------------------------------------------

    if chart_type == "auto":

        if datetime_columns and numeric_columns:
            chart_type = "line"

        elif categorical_columns and numeric_columns:
            chart_type = "bar"

        elif len(numeric_columns) >= 2:
            chart_type = "scatter"

        elif len(numeric_columns) == 1:
            chart_type = "histogram"

        elif categorical_columns:
            chart_type = "bar"

        else:
            return None

    # ------------------------------------------------
    # 1. BAR CHART
    # ------------------------------------------------

    if chart_type == "bar":

        if categorical_columns and numeric_columns:

            x_column = categorical_columns[0]
            y_column = numeric_columns[0]

            fig = px.bar(
                chart_df,
                x=x_column,
                y=y_column,
                title=f"{y_column} by {x_column}",
                text=y_column,
                color=x_column
            )

            fig.update_traces(
                texttemplate="%{text:.2s}",
                textposition="outside"
            )

        elif categorical_columns:

            fig = px.histogram(
                chart_df,
                x=categorical_columns[0],
                title=f"Count by {categorical_columns[0]}",
                color=categorical_columns[0]
            )

        else:
            return None

    # ------------------------------------------------
    # 2. LINE CHART
    # ------------------------------------------------

    elif chart_type == "line":

        if not datetime_columns or not numeric_columns:
            return None

        fig = px.line(
            chart_df,
            x=datetime_columns[0],
            y=numeric_columns[0],
            title=f"{numeric_columns[0]} Trend",
            markers=True
        )

    # ------------------------------------------------
    # 3. PIE CHART
    # ------------------------------------------------

    elif chart_type == "pie":

        if not categorical_columns or not numeric_columns:
            return None

        fig = px.pie(
            chart_df,
            names=categorical_columns[0],
            values=numeric_columns[0],
            title=f"{numeric_columns[0]} Distribution",
            hole=0
        )

    # ------------------------------------------------
    # 4. DONUT CHART
    # ------------------------------------------------

    elif chart_type == "donut":

        if not categorical_columns or not numeric_columns:
            return None

        fig = px.pie(
            chart_df,
            names=categorical_columns[0],
            values=numeric_columns[0],
            title=f"{numeric_columns[0]} Distribution",
            hole=0.5
        )

    # ------------------------------------------------
    # 5. SCATTER CHART
    # ------------------------------------------------

    elif chart_type == "scatter":

        if len(numeric_columns) < 2:
            return None

        fig = px.scatter(
            chart_df,
            x=numeric_columns[0],
            y=numeric_columns[1],
            title="Relationship Between Numeric Variables",
            template="plotly_white"
        )

    # ------------------------------------------------
    # 6. HISTOGRAM
    # ------------------------------------------------

    elif chart_type == "histogram":

        if not numeric_columns:
            return None

        fig = px.histogram(
            chart_df,
            x=numeric_columns[0],
            title=f"Distribution of {numeric_columns[0]}",
            template="plotly_white"
        )

    else:
        return None

    # ------------------------------------------------
    # COMMON CHART FORMATTING
    # ------------------------------------------------

    fig.update_layout(
        template="plotly_white",
        title_x=0.5,
        font=dict(
            family="Arial",
            size=12
        ),
        margin=dict(
            l=40,
            r=40,
            t=70,
            b=40
        )
    )

    return fig
