import os
import pandas as pd


RESULTS_DIR = "results"
SITES = ["New York", "London", "Tokyo", "Mumbai"]


def generate_workload_by_rank(index: int, rows: int) -> list[int]:
    dominant_site_index = index % len(SITES)

    if rows >= 30000:
        high = 1900
        medium = 800
        low = 400
    elif rows >= 15000:
        high = 1700
        medium = 700
        low = 350
    elif rows >= 8000:
        high = 1500
        medium = 600
        low = 300
    else:
        high = 1300
        medium = 500
        low = 250

    workload = [low, low, low, low]

    # Site chính có tần suất cao nhất
    workload[dominant_site_index] = high

    # Site phụ có tần suất trung bình
    secondary_site_index = (dominant_site_index + 1) % len(SITES)
    workload[secondary_site_index] = medium

    return workload


def generate_query_matrix() -> pd.DataFrame:
    os.makedirs(RESULTS_DIR, exist_ok=True)

    selected_categories_path = os.path.join(RESULTS_DIR, "selected_categories.csv")

    if not os.path.exists(selected_categories_path):
        raise FileNotFoundError(
            f"Không tìm thấy {selected_categories_path}. "
            "Hãy chạy create_fragments.py trước."
        )

    selected_categories_df = pd.read_csv(selected_categories_path)

    query_rows = []

    for index, row in selected_categories_df.iterrows():
        category = row["category"]
        rows = int(row["rows"])

        workload = generate_workload_by_rank(index, rows)

        query_rows.append([category] + workload)

    query_matrix = pd.DataFrame(
        query_rows,
        columns=["fragment"] + SITES
    )

    output_path = os.path.join(RESULTS_DIR, "query_volume_matrix.csv")
    query_matrix.to_csv(output_path, index=False)

    print("Đã tạo Query Volume Matrix tự động từ selected_categories.csv:")
    print(query_matrix)
    print(f"\nFile được lưu tại: {output_path}")

    return query_matrix


if __name__ == "__main__":
    generate_query_matrix()