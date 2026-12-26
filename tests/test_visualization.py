
import pandas as pd
from visualization_engine import create_visualization


# Sample department analytics data
df = pd.DataFrame({
    "department": [
        "IT",
        "HR",
        "Finance",
        "Marketing"
    ],
    "average_salary": [
        52500,
        35000,
        55000,
        40000
    ],
    "employee_count": [
        2,
        1,
        1,
        1
    ]
})


# Test all supported charts
chart_types = [
    "auto",
    "bar",
    "pie",
    "donut",
    "scatter",
    "histogram"
]


for chart in chart_types:

    print("\nTesting:", chart)

    try:

        fig = create_visualization(
            df,
            chart_type=chart
        )

        if fig is not None:
            print("SUCCESS:", chart, "chart created")
        else:
            print("NOT SUITABLE:", chart)

    except Exception as error:

        print("FAILED:", chart)
        print("ERROR:", error)


# Test line chart separately
time_df = pd.DataFrame({
    "month": [
        "2026-01-01",
        "2026-02-01",
        "2026-03-01",
        "2026-04-01"
    ],
    "revenue": [
        12000,
        15000,
        18000,
        22000
    ]
})

fig = create_visualization(time_df)

print("\nLine chart test:")

if fig is not None:
    print("SUCCESS: Automatic line chart created")
else:
    print("FAILED: Line chart")
