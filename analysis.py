from generate_data import build_dataset
data = build_dataset()

import math
from collections import Counter

def day_part(hour):
    if 6 <= hour <= 10:
        return "Morning"
    elif 11 <= hour <= 15:
        return "Afternoon"
    elif 16 <= hour <= 20:
        return "Evening"
    elif 21 <= hour <= 23:
        return "Late night"

print("Day Part Tests:")

test_hours = [6, 10, 11, 15, 16, 20, 21, 23]

for hour in test_hours:
    print(hour, "->", day_part(hour))

mismatch_count = 0

for order in data["orders"]:
    calculated = day_part(order["order_hour"])

    if calculated != order["day_part"]:
        mismatch_count += 1

print("Day-part mismatches:", mismatch_count)

cluster_lookup = {}

for cluster in data["clusters"]:
    cluster_lookup[cluster["cluster_id"]] = cluster["cluster_name"]


store_lookup = {}

for store in data["dark_stores"]:
    store_lookup[store["store_id"]] = store


category_lookup = {}

for category in data["categories"]:
    category_lookup[category["category_id"]] = category["category_name"]


print("Cluster lookup:", len(cluster_lookup))
print("Store lookup:", len(store_lookup))
print("Category lookup:", len(category_lookup))

store_order_counts = {}

for store in data["dark_stores"]:
    store_order_counts[store["store_id"]] = 0

for order in data["orders"]:
    store_order_counts[order["store_id"]] += 1

print("Zero-order stores:")

for store_id, count in store_order_counts.items():
    if count == 0:
        print(store_lookup[store_id]["store_name"], "Store ID:", store_id)


def segment_stats(rows):
    n = len(rows)

    if n == 0:
        return (0, 0, 0, 0, 0)

    delivery_times = [row["delivery_minutes"] for row in rows]

    compliant = sum(1 for time in delivery_times if time <= 10)

    compliance_pct = (compliant / n) * 100

    mean_delivery = sum(delivery_times) / n

    variance = sum((time - mean_delivery) ** 2 for time in delivery_times) / n
    std_dev = math.sqrt(variance)

    frequencies = Counter(delivery_times)
    highest_frequency = max(frequencies.values())

    mode = min(
        time for time, count in frequencies.items()
        if count == highest_frequency
    )

    return (
        n,
        round(compliance_pct, 1),
        round(mean_delivery, 2),
        round(std_dev, 2),
        mode
    )

all_stats = segment_stats(data["orders"])

print("\nOverall Order Statistics")
print("Total Orders:", all_stats[0])
print("Compliance (%):", all_stats[1])
print("Mean Delivery Time:", all_stats[2])
print("Standard Deviation:", all_stats[3])
print("Mode:", all_stats[4])

flag_mismatches = 0

for order in data["orders"]:
    calculated_flag = 1 if order["delivery_minutes"] <= 10 else 0

    if calculated_flag != order["within_10_min"]:
        flag_mismatches += 1

print("Compliance flag mismatches:", flag_mismatches)

print("\nHOURLY ANALYSIS")

for hour in range(6, 24):
    rows = [
        order for order in data["orders"]
        if order["order_hour"] == hour
    ]

    stats = segment_stats(rows)

    print(
        "Hour:", hour,
        "| Orders:", stats[0],
        "| Compliance:", stats[1],
        "| Mean Delivery:", stats[2]
    )

print("\nCLUSTER ANALYSIS")

for cluster_id, cluster_name in cluster_lookup.items():
    rows = [
        order for order in data["orders"]
        if store_lookup[order["store_id"]]["cluster_id"] == cluster_id
    ]

    stats = segment_stats(rows)

    print(
        "Cluster:", cluster_name,
        "| Orders:", stats[0],
        "| Compliance:", stats[1],
        "| Mean Delivery:", stats[2]
    )

print("\nCATEGORY ANALYSIS")

for category_id, category_name in category_lookup.items():
    rows = [
        order for order in data["orders"]
        if order["category_id"] == category_id
    ]

    stats = segment_stats(rows)

    print(
        "Category:", category_name,
        "| Orders:", stats[0],
        "| Compliance:", stats[1],
        "| Mean Delivery:", stats[2]
    )

print("\nDAY-PART ANALYSIS")

day_parts = ["Morning", "Afternoon", "Evening", "Late night"]

for part in day_parts:
    rows = [
        order for order in data["orders"]
        if order["day_part"] == part
    ]

    stats = segment_stats(rows)

    print(
        "Day Part:", part,
        "| Orders:", stats[0],
        "| Compliance:", stats[1],
        "| Mean Delivery:", stats[2]
    )

hourly_results = []

for hour in range(6, 24):
    rows = [
        order for order in data["orders"]
        if order["order_hour"] == hour
    ]

    stats = segment_stats(rows)

    if stats[0] >= 100:
        hourly_results.append((hour, stats[0], stats[1]))

lowest_hour = min(hourly_results, key=lambda x: x[2])
highest_hour = max(hourly_results, key=lambda x: x[2])

print("\nHOUR PERFORMANCE")
print("Lowest compliance hour:", lowest_hour)
print("Highest compliance hour:", highest_hour)

print("\nCLUSTER / DAY-PART ANALYSIS")

cell_results = []

for cluster_id, cluster_name in cluster_lookup.items():
    for part in day_parts:
        rows = [
            order for order in data["orders"]
            if store_lookup[order["store_id"]]["cluster_id"] == cluster_id
            and order["day_part"] == part
        ]

        stats = segment_stats(rows)

        cell_results.append({
            "cluster_id": cluster_id,
            "cluster_name": cluster_name,
            "day_part": part,
            "orders": stats[0],
            "compliance": stats[1],
            "mean_delivery": stats[2],
            "late_orders": sum(
                1 for order in rows
                if order["delivery_minutes"] > 10
            )
        })

for cell in cell_results:
    print(
        cell["cluster_name"],
        "|", cell["day_part"],
        "| Orders:", cell["orders"],
        "| Compliance:", cell["compliance"],
        "| Late Orders:", cell["late_orders"]
    )

print("\nTotal cells:", len(cell_results))

qualifying_cells = [
    cell for cell in cell_results
    if cell["orders"] >= 100
]

print("\nQUALIFYING CELLS")
print("Number of qualifying cells:", len(qualifying_cells))

worst_three = sorted(
    qualifying_cells,
    key=lambda cell: cell["compliance"]
)[:3]

print("\nTOP 3 BOTTLENECK CELLS")

for rank, cell in enumerate(worst_three, start=1):
    print(
        "Rank:", rank,
        "| Cluster:", cell["cluster_name"],
        "| Day Part:", cell["day_part"],
        "| Orders:", cell["orders"],
        "| Compliance:", cell["compliance"],
        "| Late Orders:", cell["late_orders"]
    )

non_qualifying_cells = [
    cell for cell in cell_results
    if cell["orders"] < 100
]

worst_non_qualifying = min(
    non_qualifying_cells,
    key=lambda cell: cell["compliance"]
)

print("\nWORST NON-QUALIFYING CELL")
print(worst_non_qualifying)

overall_pick = sum(
    order["pick_minutes"] for order in data["orders"]
) / len(data["orders"])

overall_ride = sum(
    order["ride_minutes"] for order in data["orders"]
) / len(data["orders"])

print("\nSTAGE DIAGNOSIS")

print("Overall average pick time:", round(overall_pick, 2))
print("Overall average ride time:", round(overall_ride, 2))

for cell in worst_three:
    rows = [
        order for order in data["orders"]
        if store_lookup[order["store_id"]]["cluster_id"] == cell["cluster_id"]
        and order["day_part"] == cell["day_part"]
    ]

    avg_pick = sum(
        order["pick_minutes"] for order in rows
    ) / len(rows)

    avg_ride = sum(
        order["ride_minutes"] for order in rows
    ) / len(rows)

    print("\n", cell["cluster_name"], "-", cell["day_part"])
    print("Average pick time:", round(avg_pick, 2))
    print("Average ride time:", round(avg_ride, 2))
    print("Pick time excess:", round(avg_pick - overall_pick, 2))
    print("Ride time excess:", round(avg_ride - overall_ride, 2))

print("\nCATEGORY-DRIVEN BOTTLENECK CHECK")

for cell in worst_three:
    rows = [
        order for order in data["orders"]
        if store_lookup[order["store_id"]]["cluster_id"] == cell["cluster_id"]
        and order["day_part"] == cell["day_part"]
    ]

    print("\n", cell["cluster_name"], "-", cell["day_part"])

    category_driven = False

    for category_id, category_name in category_lookup.items():
        category_rows = [
            order for order in rows
            if order["category_id"] == category_id
        ]

        other_rows = [
            order for order in rows
            if order["category_id"] != category_id
        ]

        if len(category_rows) >= 20 and len(other_rows) > 0:
            category_compliance = segment_stats(category_rows)[1]
            other_compliance = segment_stats(other_rows)[1]

            gap = other_compliance - category_compliance

            if gap >= 20:
                category_driven = True

                print(
                    "Category:", category_name,
                    "| Orders:", len(category_rows),
                    "| Category compliance:", category_compliance,
                    "| Other compliance:", other_compliance,
                    "| Gap:", gap
                )
                category_pick = sum(order["pick_minutes"] for order in category_rows) / len(category_rows)
                other_pick = sum(order["pick_minutes"] for order in other_rows) / len(other_rows)

                print("Category average pick time:", round(category_pick, 2))
                print("Other categories average pick time:", round(other_pick, 2))

    if not category_driven:
        print("No category-driven bottleneck found.")

print("\nCITY-LEVEL WEEKLY COMPLIANCE")

for city in sorted(set(cluster["city"] for cluster in data["clusters"])):

    early_orders = [
        order for order in data["orders"]
        if next(
            cluster["city"]
            for cluster in data["clusters"]
            if cluster["cluster_id"] ==
            store_lookup[order["store_id"]]["cluster_id"]
        ) == city
        and order["order_week"] in [1, 2]
    ]

    late_orders = [
        order for order in data["orders"]
        if next(
            cluster["city"]
            for cluster in data["clusters"]
            if cluster["cluster_id"] ==
            store_lookup[order["store_id"]]["cluster_id"]
        ) == city
        and order["order_week"] in [7, 8]
    ]

    early_compliance = segment_stats(early_orders)[1]
    late_compliance = segment_stats(late_orders)[1]

    print(
        city,
        "| Weeks 1-2:", early_compliance,
        "| Weeks 7-8:", late_compliance,
        "| Decline:", round(early_compliance - late_compliance, 1)
    )

print("\nWEEKLY COMPLIANCE OUTSIDE BOTTLENECKS")

for city in sorted(set(cluster["city"] for cluster in data["clusters"])):

    early_orders = []
    late_orders = []

    for order in data["orders"]:

        cluster_id = store_lookup[order["store_id"]]["cluster_id"]

        city_name = next(
            cluster["city"]
            for cluster in data["clusters"]
            if cluster["cluster_id"] == cluster_id
        )

        is_bottleneck = any(
            cell["cluster_id"] == cluster_id
            and cell["day_part"] == order["day_part"]
            for cell in worst_three
        )

        if city_name == city and not is_bottleneck:

            if order["order_week"] in [1, 2]:
                early_orders.append(order)

            elif order["order_week"] in [7, 8]:
                late_orders.append(order)

    early_compliance = segment_stats(early_orders)[1]
    late_compliance = segment_stats(late_orders)[1]

    decline = round(early_compliance - late_compliance, 1)

    print(
        city,
        "| Weeks 1-2:", early_compliance,
        "| Weeks 7-8:", late_compliance,
        "| Remaining decline:", decline
    )

print("\nH2: FRESH PRODUCE CHECK OUTSIDE KORAMANGALA-HSR AFTERNOON")

fresh_orders = []
other_orders = []

for order in data["orders"]:

    cluster_id = store_lookup[order["store_id"]]["cluster_id"]

    is_koramangala_afternoon = (
        cluster_lookup[cluster_id] == "Koramangala-HSR"
        and order["day_part"] == "Afternoon"
    )

    if not is_koramangala_afternoon:

        if category_lookup[order["category_id"]] == "Fresh Produce":
            fresh_orders.append(order)
        else:
            other_orders.append(order)

fresh_compliance = segment_stats(fresh_orders)[1]
other_compliance = segment_stats(other_orders)[1]

gap = other_compliance - fresh_compliance

print("Fresh Produce orders:", len(fresh_orders))
print("Fresh Produce compliance:", fresh_compliance)
print("Other categories compliance:", other_compliance)
print("Compliance gap:", gap)


# ==========================================
# D2 - DASHBOARD DATA PREPARATION
# ==========================================

import csv

cluster_city_lookup = {}

for cluster in data["clusters"]:
    cluster_city_lookup[cluster["cluster_id"]] = cluster["city"]


# SHEET 1: WEEKLY COMPLIANCE BY CITY

weekly_rows = []

for city in sorted(set(cluster_city_lookup.values())):
    for week in range(1, 9):

        rows = [
            order for order in data["orders"]
            if cluster_city_lookup[
                store_lookup[order["store_id"]]["cluster_id"]
            ] == city
            and order["order_week"] == week
        ]

        stats = segment_stats(rows)

        weekly_rows.append({
            "city": city,
            "order_week": week,
            "total_orders": stats[0],
            "compliant_orders": sum(
                1 for order in rows
                if order["delivery_minutes"] <= 10
            ),
            "compliance_pct": stats[1]
        })


# SHEET 2: HOURLY COMPLIANCE

hourly_rows = []

for hour in range(6, 24):

    rows = [
        order for order in data["orders"]
        if order["order_hour"] == hour
    ]

    stats = segment_stats(rows)

    hourly_rows.append({
        "order_hour": hour,
        "total_orders": stats[0],
        "compliant_orders": sum(
            1 for order in rows
            if order["delivery_minutes"] <= 10
        ),
        "compliance_pct": stats[1],
        "mean_delivery_minutes": stats[2],
        "late_orders": sum(
            1 for order in rows
            if order["delivery_minutes"] > 10
        )
    })


# SHEET 3: CLUSTER / DAY-PART HEATMAP

heatmap_rows = []

for cell in cell_results:

    heatmap_rows.append({
        "cluster_name": cell["cluster_name"],
        "city": cluster_city_lookup[cell["cluster_id"]],
        "day_part": cell["day_part"],
        "total_orders": cell["orders"],
        "compliance_pct": cell["compliance"],
        "mean_delivery_minutes": cell["mean_delivery"],
        "late_orders": cell["late_orders"]
    })


# SHEET 4: LATE-ORDER SOURCES

late_source_rows = []

for cell in worst_three:

    rows = [
        order for order in data["orders"]
        if store_lookup[order["store_id"]]["cluster_id"]
        == cell["cluster_id"]
        and order["day_part"] == cell["day_part"]
        and order["delivery_minutes"] > 10
    ]

    late_source_rows.append({
        "late_order_source": (
            cell["cluster_name"] + " - " + cell["day_part"]
        ),
        "late_orders": len(rows),
        "late_order_value_inr": sum(
            order["order_value_inr"] for order in rows
        )
    })


# Combine all remaining cells

bottleneck_keys = {
    (cell["cluster_id"], cell["day_part"])
    for cell in worst_three
}

other_late_orders = [
    order for order in data["orders"]
    if order["delivery_minutes"] > 10
    and (
        store_lookup[order["store_id"]]["cluster_id"],
        order["day_part"]
    ) not in bottleneck_keys
]

late_source_rows.append({
    "late_order_source": "All Other Cells",
    "late_orders": len(other_late_orders),
    "late_order_value_inr": sum(
        order["order_value_inr"] for order in other_late_orders
    )
})


# WRITE ALL FOUR CSV FILES

def write_csv(filename, rows):
    with open(filename, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=rows[0].keys()
        )
        writer.writeheader()
        writer.writerows(rows)


write_csv("sheet1_weekly_compliance.csv", weekly_rows)
write_csv("sheet2_hourly_compliance.csv", hourly_rows)
write_csv("sheet3_cluster_daypart_heatmap.csv", heatmap_rows)
write_csv("sheet4_late_order_sources.csv", late_source_rows)


print("\nD2 DASHBOARD DATA FILES CREATED")
print("Sheet 1 rows:", len(weekly_rows))
print("Sheet 2 rows:", len(hourly_rows))
print("Sheet 3 rows:", len(heatmap_rows))
print("Sheet 4 rows:", len(late_source_rows))
print("Total late orders:", sum(
    row["late_orders"] for row in late_source_rows
))



# ==========================================
# D3 - PRIORITISED OPERATIONAL FIXES
# ==========================================

print("\nD3: EXPECTED BOTTLENECK IMPROVEMENT")

# Identify orders outside the three bottleneck cells

outside_orders = []

for order in data["orders"]:

    cluster_id = store_lookup[order["store_id"]]["cluster_id"]

    is_bottleneck = any(
        cell["cluster_id"] == cluster_id
        and cell["day_part"] == order["day_part"]
        for cell in worst_three
    )

    if not is_bottleneck:
        outside_orders.append(order)


# Calculate baseline compliance outside bottlenecks

baseline_compliance = segment_stats(outside_orders)[1]

print("Compliance outside bottlenecks:", baseline_compliance)


# Calculate expected recovered late orders for each bottleneck

fix_results = []

for cell in worst_three:

    expected_gain = round(
        cell["orders"] *
        (baseline_compliance - cell["compliance"]) / 100
    )

    fix_results.append({
        "cluster": cell["cluster_name"],
        "day_part": cell["day_part"],
        "orders": cell["orders"],
        "current_compliance": cell["compliance"],
        "baseline_compliance": baseline_compliance,
        "expected_recovered_late_orders": expected_gain
    })


# Rank fixes by expected gain

fix_results.sort(
    key=lambda item: item["expected_recovered_late_orders"],
    reverse=True
)

print("\nPRIORITISED FIXES")

for rank, fix in enumerate(fix_results, start=1):

    print("\nRank:", rank)
    print("Cluster:", fix["cluster"])
    print("Day Part:", fix["day_part"])
    print("Orders:", fix["orders"])
    print("Current Compliance:", fix["current_compliance"])
    print("Outside Bottleneck Compliance:", fix["baseline_compliance"])
    print(
        "Expected Recovered Late Orders:",
        fix["expected_recovered_late_orders"]
    )

print(
    "\nTotal Expected Recovered Late Orders:",
    sum(
        fix["expected_recovered_late_orders"]
        for fix in fix_results
    )
)
