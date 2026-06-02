import os
import pandas as pd


DATASET_PATH = "data/News_Category_Dataset_v3.json"
OUTPUT_DIR = "fragments"
RESULTS_DIR = "results"


def make_safe_filename(category: str) -> str:
    return (
        category
        .replace(" & ", "_AND_")
        .replace(" ", "_")
        .replace("&", "AND")
        .replace("/", "_")
        .upper()
    )


def create_fragments():
    if not os.path.exists(DATASET_PATH):
        raise FileNotFoundError(f"Không tìm thấy dataset: {DATASET_PATH}")

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    os.makedirs(RESULTS_DIR, exist_ok=True)

    print("Đang đọc dữ liệu toàn cục NewsArticles...")
    df = pd.read_json(DATASET_PATH, lines=True)

    # Tạo khóa định danh nội bộ
    df = df.reset_index().rename(columns={"index": "article_id"})

    required_columns = {
        "article_id",
        "link",
        "headline",
        "category",
        "short_description",
        "authors",
        "date"
    }

    missing_columns = required_columns - set(df.columns)

    if missing_columns:
        raise ValueError(f"Dataset thiếu các cột bắt buộc: {missing_columns}")

    print(f"Tổng số dòng trong dataset gốc: {len(df):,}")

    # Lấy tự động top 10 category có số lượng bài báo lớn nhất
    top_10_categories = (
        df["category"]
        .value_counts()
        .head(10)
        .index
        .tolist()
    )

    print("\nTop 10 category có số lượng bài báo lớn nhất:")
    for index, category in enumerate(top_10_categories, start=1):
        count = len(df[df["category"] == category])
        print(f"{index}. {category}: {count:,} bài báo")

    selected_df = df[df["category"].isin(top_10_categories)].copy()
    expected_total_rows = len(selected_df)

    print("\nBắt đầu phân mảnh ngang theo category...")
    print("-" * 80)

    fragment_metadata = []
    total_fragment_rows = 0

    for index, category in enumerate(top_10_categories, start=1):
        fragment_df = selected_df[selected_df["category"] == category].copy()

        safe_name = make_safe_filename(category)
        filename = f"Fragment_{safe_name}.jsonl"
        file_path = os.path.join(OUTPUT_DIR, filename)

        fragment_df.to_json(
            file_path,
            orient="records",
            lines=True,
            force_ascii=False
        )

        size_bytes = os.path.getsize(file_path)
        size_mb = size_bytes / (1024 * 1024)

        rows = len(fragment_df)
        total_fragment_rows += rows

        fragment_metadata.append({
            "fragment_id": f"F{index}",
            "category": category,
            "rows": rows,
            "size_mb": round(size_mb, 4),
            "file_path": file_path
        })

        print(f"Đã tạo fragment: {filename}")
        print(f"  Fragment ID: F{index}")
        print(f"  Category: {category}")
        print(f"  Rows: {rows:,}")
        print(f"  DataSize: {size_mb:.4f} MB")
        print()

    print("-" * 80)
    print("KIỂM TRA COMPLETENESS")
    print(f"Expected rows từ 10 category được chọn: {expected_total_rows:,}")
    print(f"Tổng rows của 10 fragments: {total_fragment_rows:,}")

    if total_fragment_rows == expected_total_rows:
        print("Completeness check: PASSED")
    else:
        print("Completeness check: FAILED")

    metadata_df = pd.DataFrame(fragment_metadata)

    fragment_sizes_path = os.path.join(RESULTS_DIR, "fragment_sizes.csv")
    metadata_df.to_csv(fragment_sizes_path, index=False)

    selected_categories_path = os.path.join(RESULTS_DIR, "selected_categories.csv")
    metadata_df[["fragment_id", "category", "rows"]].to_csv(
        selected_categories_path,
        index=False
    )

    print("\nĐã xuất metadata fragment tại:")
    print(fragment_sizes_path)

    print("\nĐã xuất danh sách top 10 category tại:")
    print(selected_categories_path)

    print("\nTỔNG HỢP DataSize cho Communication Cost:")
    for item in fragment_metadata:
        print(f"{item['category']}: {item['size_mb']} MB")


if __name__ == "__main__":
    create_fragments()