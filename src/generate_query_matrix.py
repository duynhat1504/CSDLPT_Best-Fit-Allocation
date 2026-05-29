import os
import pandas as pd


RESULTS_DIR = "results"

QUERY_VOLUME_DATA = [
    # New York: trung tâm chính trị / kinh doanh
    ["POLITICS", 1800, 600, 300, 500],
    ["BUSINESS", 1900, 800, 400, 600],

    # London: giải trí / thời trang / xã hội
    ["ENTERTAINMENT", 600, 1800, 500, 700],
    ["STYLE & BEAUTY", 700, 1700, 600, 400],
    ["QUEER VOICES", 400, 1200, 200, 300],

    # Tokyo: du lịch / ẩm thực
    ["TRAVEL", 500, 600, 1800, 400],
    ["FOOD & DRINK", 600, 700, 1600, 500],

    # Mumbai: sức khỏe / đời sống / gia đình
    ["WELLNESS", 400, 500, 600, 1700],
    ["HEALTHY LIVING", 300, 400, 500, 1600],
    ["PARENTING", 500, 600, 400, 1500],
]


def generate_query_matrix() -> pd.DataFrame:
    os.makedirs(RESULTS_DIR, exist_ok=True)

    query_matrix = pd.DataFrame(
        QUERY_VOLUME_DATA,
        columns=["fragment", "New York", "London", "Tokyo", "Mumbai"]
    )

    output_path = os.path.join(RESULTS_DIR, "query_volume_matrix.csv")
    query_matrix.to_csv(output_path, index=False)

    print("Đã tạo Query Volume Matrix:")
    print(query_matrix)
    print(f"\nFile được lưu tại: {output_path}")

    return query_matrix


if __name__ == "__main__":
    generate_query_matrix()