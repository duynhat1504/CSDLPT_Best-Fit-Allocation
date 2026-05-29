from create_fragments import create_fragments
from generate_query_matrix import generate_query_matrix
from allocation import greedy_best_fit_allocation
from reconstruct import validate_reconstruction
from failure_simulation import simulate_site_failure, simulate_missing_fragment


def main():
    print("=" * 100)
    print("GLOBAL NEWS AGENCY - BEST-FIT ALLOCATION DEMO")
    print("Category 1 - Topic 6: Fragmentation and Data Distribution")
    print("=" * 100)

    print("\nBƯỚC 1: TẠO 10 FRAGMENTS TỪ DATASET")
    print("-" * 100)
    create_fragments()

    print("\nBƯỚC 2: TẠO QUERY VOLUME MATRIX")
    print("-" * 100)
    generate_query_matrix()

    print("\nBƯỚC 3: CHẠY GREEDY BEST-FIT ALLOCATION")
    print("-" * 100)
    greedy_best_fit_allocation()

    print("\nBƯỚC 4: KIỂM TRA RECONSTRUCTION BẰNG UNION ALL")
    print("-" * 100)
    validate_reconstruction()

    print("\nBƯỚC 5: MÔ PHỎNG SITE FAILURE")
    print("-" * 100)
    simulate_site_failure("Mumbai")

    print("\nBƯỚC 6: MÔ PHỎNG MẤT/HỎNG FRAGMENT")
    print("-" * 100)
    simulate_missing_fragment("TRAVEL")

    print("\n" + "=" * 100)
    print("DEMO HOÀN TẤT")
    print("Các file kết quả đã được lưu trong thư mục results/")
    print("=" * 100)


if __name__ == "__main__":
    main()