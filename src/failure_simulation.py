import os
import time
import urllib.error
import urllib.request
import pandas as pd


RESULTS_DIR = "results"
FRAGMENTS_DIR = "fragments"
SITES = ["New York", "London", "Tokyo", "Mumbai"]


def make_safe_filename(category: str) -> str:
    return (
        category
        .replace(" & ", "_AND_")
        .replace(" ", "_")
        .replace("&", "AND")
        .replace("/", "_")
        .upper()
    )


def request_fragment_from_site(site: str, fragment: str):
    # Use a guaranteed invalid DNS suffix to trigger a real network error.
    safe_fragment = make_safe_filename(fragment).lower()
    host = f"{site.lower().replace(' ', '-')}.invalid"
    url = f"https://{host}/fragments/{safe_fragment}"
    with urllib.request.urlopen(url, timeout=2) as response:
        return response.status, response.reason


def request_fragment_from_alive_site(fragment: str):
    safe_fragment = make_safe_filename(fragment)
    file_path = os.path.join(FRAGMENTS_DIR, f"Fragment_{safe_fragment}.jsonl")

    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Fragment file not found: {file_path}")

    with open(file_path, "r", encoding="utf-8") as fragment_file:
        first_line = fragment_file.readline()
        if not first_line:
            raise ValueError(f"Fragment file is empty: {file_path}")

    return "SUCCESS", file_path


def simulate_site_failure(failed_site: str):
    print("=" * 80)
    print(f"KỊCH BẢN LỖI 1: NODE {failed_site.upper()} BỊ SẬP")
    print("=" * 80)

    allocation_path = os.path.join(RESULTS_DIR, "allocation_result.csv")
    query_matrix_path = os.path.join(RESULTS_DIR, "query_volume_matrix.csv")

    if not os.path.exists(allocation_path):
        print("Lỗi: Không tìm thấy allocation_result.csv. Hãy chạy allocator.py trước.")
        return

    if not os.path.exists(query_matrix_path):
        print("Lỗi: Không tìm thấy query_volume_matrix.csv. Hãy chạy generate_query_matrix.py trước.")
        return

    alloc_df = pd.read_csv(allocation_path)
    query_matrix = pd.read_csv(query_matrix_path)

    failed_fragments = alloc_df[
        alloc_df["assigned_site"] == failed_site
    ]["fragment"].tolist()

    alive_fragments = alloc_df[
        alloc_df["assigned_site"] != failed_site
    ]["fragment"].tolist()

    print(f"[HỆ THỐNG] {failed_site} Server vừa bị sập do mất điện hoặc ngắt mạng...")
    time.sleep(1)

    print("\n1. Kiểm tra truy vấn đến dữ liệu nằm tại node bị lỗi")

    if failed_fragments:
        test_frag = failed_fragments[0]

        print(f"   -> Client yêu cầu lấy fragment '{test_frag}' từ {failed_site}...")
        time.sleep(1)
        try:
            status, reason = request_fragment_from_site(failed_site, test_frag)
            print(f"   -> HTTP {status} {reason}")
        except Exception as error:
            print(f"   -> {type(error).__name__}: {error}")
    else:
        print(f"   -> Không có fragment nào được phân bổ tại {failed_site}.")
        print("   -> Site failure không làm mất khả dụng dữ liệu trong trường hợp này.")

    print("\n2. Kiểm tra truy vấn đến dữ liệu nằm tại các node còn hoạt động")

    if alive_fragments:
        test_alive = alive_fragments[0]

        alive_site = alloc_df[
            alloc_df["fragment"] == test_alive
        ]["assigned_site"].iloc[0]

        print(f"   -> Client yêu cầu lấy fragment '{test_alive}' từ {alive_site}...")
        time.sleep(1)
        try:
            status, file_path = request_fragment_from_alive_site(test_alive)
            print(f"   -> status={status}; source={file_path}")
        except Exception as error:
            print(f"   -> status=FAILED; error={type(error).__name__}: {error}")

    affected_queries = 0

    for fragment in failed_fragments:
        row = query_matrix[query_matrix["fragment"] == fragment].iloc[0]
        affected_queries += row[SITES].sum()

    total_queries = query_matrix[SITES].sum().sum()

    availability_loss_percent = (
        affected_queries / total_queries * 100
        if total_queries > 0 else 0
    )

    result = {
        "failed_site": failed_site,
        "affected_fragments": ", ".join(failed_fragments),
        "number_of_affected_fragments": len(failed_fragments),
        "affected_queries_per_day": int(affected_queries),
        "total_queries_per_day": int(total_queries),
        "availability_loss_percent": round(availability_loss_percent, 2),
        "status": "SITE_UNAVAILABLE"
    }

    result_df = pd.DataFrame([result])

    output_path = os.path.join(
        RESULTS_DIR,
        f"site_failure_{failed_site.replace(' ', '_').lower()}.csv"
    )

    result_df.to_csv(output_path, index=False)

    print("\n3. Tổng hợp ảnh hưởng của lỗi")
    print(f"   -> Số fragment bị ảnh hưởng: {len(failed_fragments)}")
    print(f"   -> Các fragment bị ảnh hưởng: {failed_fragments}")
    print(f"   -> Tổng query/ngày bị ảnh hưởng: {affected_queries:,}")
    print(f"   -> Tổng query/ngày toàn hệ thống: {total_queries:,}")
    print(f"   -> Tỷ lệ ảnh hưởng availability: {availability_loss_percent:.2f}%")
    print(f"\nKết quả được lưu tại: {output_path}")


def simulate_missing_fragment(fragment_name: str):
    print("\n" + "=" * 80)
    print(f"KỊCH BẢN LỖI 2: HỎNG/MẤT FRAGMENT '{fragment_name.upper()}'")
    print("=" * 80)

    safe_name = make_safe_filename(fragment_name)
    file_path = os.path.join(FRAGMENTS_DIR, f"Fragment_{safe_name}.jsonl")
    temp_path = file_path + ".bak"

    if not os.path.exists(file_path):
        print(f"Lỗi kịch bản: File {file_path} không tồn tại.")
        print("Hãy kiểm tra lại tên category hoặc cách đặt tên file trong create_fragments.py.")
        return

    if os.path.exists(temp_path):
        print(f"Lỗi kịch bản: File backup {temp_path} đã tồn tại.")
        print("Hãy xóa file .bak cũ hoặc đổi tên lại trước khi chạy.")
        return

    try:
        print(f"[HỆ THỐNG] Mô phỏng sự cố: Đang ẩn file {file_path}...")
        os.rename(file_path, temp_path)
        time.sleep(1)

        print("\n[HỆ THỐNG] Bắt đầu chạy kiểm tra reconstruction bằng UNION ALL...")
        time.sleep(1)

        if not os.path.exists(file_path):
            raise FileNotFoundError(
                f"Không tìm thấy fragment '{fragment_name}' tại {file_path}"
            )

    except FileNotFoundError as error:
        print(f"   -> {type(error).__name__}: {error}")
        print(
            "   -> Điều này vi phạm Completeness Rule trong phân mảnh ngang. "
            "Nếu hệ thống không có replication, việc mất một fragment sẽ làm "
            "bảng toàn cục sau reconstruction bị thiếu dữ liệu."
        )

        result_df = pd.DataFrame([{
            "fragment": fragment_name,
            "file_path": file_path,
            "status": "MISSING",
            "reconstruction_status": "FAILED",
            "reason": "Fragment file not found"
        }])

        output_path = os.path.join(
            RESULTS_DIR,
            f"missing_fragment_{safe_name.lower()}.csv"
        )

        result_df.to_csv(output_path, index=False)
        print(f"\nKết quả được lưu tại: {output_path}")

    finally:
        if os.path.exists(temp_path):
            os.rename(temp_path, file_path)
            print("\n[HỆ THỐNG] Đã khôi phục file fragment về trạng thái ban đầu.")


if __name__ == "__main__":
    simulate_site_failure("Mumbai")
    simulate_missing_fragment("TRAVEL")