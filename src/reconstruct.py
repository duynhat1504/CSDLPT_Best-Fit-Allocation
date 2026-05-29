import os
import pandas as pd

FRAGMENTS_DIR = "fragments"
RESULTS_DIR = "results"

TOP_10_CATEGORIES = [
    "POLITICS",
    "WELLNESS",
    "ENTERTAINMENT",
    "TRAVEL",
    "STYLE & BEAUTY",
    "PARENTING",
    "HEALTHY LIVING",
    "QUEER VOICES",
    "FOOD & DRINK",
    "BUSINESS",
]


def make_safe_filename(category: str) -> str:
    return (
        category
        .replace(" & ", "_AND_")
        .replace(" ", "_")
        .replace("&", "AND")
        .replace("/", "_")
        .upper()
    )


def get_fragment_file_path(category: str) -> str:
    safe_name = make_safe_filename(category)
    return os.path.join(FRAGMENTS_DIR, f"Fragment_{safe_name}.jsonl")


def reconstruct_global_relation() -> pd.DataFrame:

    os.makedirs(RESULTS_DIR, exist_ok=True)

    reconstructed_parts = []
    reconstruction_log = []

    print("Bắt đầu tái tạo quan hệ toàn cục NewsArticles_10 bằng UNION ALL...")
    print("-" * 80)

    for category in TOP_10_CATEGORIES:
        file_path = get_fragment_file_path(category)

        if not os.path.exists(file_path):
            raise FileNotFoundError(
                f"Không tìm thấy fragment: {category} tại đường dẫn {file_path}"
            )

        fragment_df = pd.read_json(file_path, lines=True)
        reconstructed_parts.append(fragment_df)

        reconstruction_log.append({
            "fragment": category,
            "file_path": file_path,
            "rows": len(fragment_df),
            "status": "FOUND"
        })

        print(f"Đã đọc fragment {category}: {len(fragment_df):,} dòng")

    reconstructed_df = pd.concat(reconstructed_parts, ignore_index=True)

    output_path = os.path.join(RESULTS_DIR, "reconstructed_news_articles.jsonl")
    reconstructed_df.to_json(
        output_path,
        orient="records",
        lines=True,
        force_ascii=False
    )

    log_df = pd.DataFrame(reconstruction_log)
    log_path = os.path.join(RESULTS_DIR, "reconstruction_log.csv")
    log_df.to_csv(log_path, index=False)

    print("-" * 80)
    print("Tái tạo hoàn tất.")
    print(f"Tổng số dòng sau khi reconstruct: {len(reconstructed_df):,}")
    print(f"File tái tạo được lưu tại: {output_path}")
    print(f"Log tái tạo được lưu tại: {log_path}")

    return reconstructed_df


def validate_reconstruction():

    fragment_sizes_path = os.path.join(RESULTS_DIR, "fragment_sizes.csv")

    if not os.path.exists(fragment_sizes_path):
        raise FileNotFoundError(
            f"Không tìm thấy file metadata fragment: {fragment_sizes_path}. "
            "Hãy chạy create_fragments.py trước."
        )

    fragment_sizes_df = pd.read_csv(fragment_sizes_path)
    expected_rows = fragment_sizes_df["rows"].sum()

    reconstructed_df = reconstruct_global_relation()
    actual_rows = len(reconstructed_df)

    print("\n" + "-" * 80)
    print("KIỂM TRA RECONSTRUCTION")
    print(f"Expected rows từ 10 fragments: {expected_rows:,}")
    print(f"Actual rows sau khi reconstruct: {actual_rows:,}")

    if expected_rows == actual_rows:
        status = "PASSED"
        print("Reconstruction Check: PASSED")
    else:
        status = "FAILED"
        print("Reconstruction Check: FAILED")

    result_df = pd.DataFrame([{
        "expected_rows": expected_rows,
        "actual_rows": actual_rows,
        "missing_rows": expected_rows - actual_rows,
        "status": status
    }])

    result_path = os.path.join(RESULTS_DIR, "reconstruction_result.csv")
    result_df.to_csv(result_path, index=False)

    print(f"Kết quả kiểm tra được lưu tại: {result_path}")

    return result_df


if __name__ == "__main__":
    validate_reconstruction()