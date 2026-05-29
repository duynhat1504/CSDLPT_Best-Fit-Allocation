import os
import pandas as pd


RESULTS_DIR = "results"
SITES = ["New York", "London", "Tokyo", "Mumbai"]


def calculate_fragment_cost(fragment: str, assigned_site: str, query_matrix: pd.DataFrame, fragment_sizes: dict) -> float:

    row = query_matrix[query_matrix["fragment"] == fragment].iloc[0]
    data_size = fragment_sizes[fragment]

    total_cost = 0.0

    for site in SITES:
        frequency = row[site]
        if site != assigned_site:
            total_cost += frequency * data_size

    return total_cost


def greedy_best_fit_allocation():
    os.makedirs(RESULTS_DIR, exist_ok=True)

    fragment_sizes_path = os.path.join(RESULTS_DIR, "fragment_sizes.csv")
    query_matrix_path = os.path.join(RESULTS_DIR, "query_volume_matrix.csv")

    if not os.path.exists(fragment_sizes_path):
        raise FileNotFoundError(f"Không tìm thấy file: {fragment_sizes_path}")

    if not os.path.exists(query_matrix_path):
        raise FileNotFoundError(f"Không tìm thấy file: {query_matrix_path}")

    fragment_sizes_df = pd.read_csv(fragment_sizes_path)
    query_matrix = pd.read_csv(query_matrix_path)

    fragment_sizes = dict(
        zip(fragment_sizes_df["category"], fragment_sizes_df["size_mb"])
    )

    allocation_results = []

    print("Bắt đầu chạy thuật toán Greedy Best-Fit Allocation...")
    print("-" * 90)

    for _, row in query_matrix.iterrows():
        fragment = row["fragment"]

        best_site = None
        best_cost = float("inf")
        site_costs = {}

        for site in SITES:
            cost = calculate_fragment_cost(
                fragment=fragment,
                assigned_site=site,
                query_matrix=query_matrix,
                fragment_sizes=fragment_sizes
            )

            site_costs[site] = cost

            if cost < best_cost:
                best_cost = cost
                best_site = site

        allocation_results.append({
            "fragment": fragment,
            "data_size_mb": round(fragment_sizes[fragment], 4),
            "assigned_site": best_site,
            "min_communication_cost": round(best_cost, 4),
            "cost_if_new_york": round(site_costs["New York"], 4),
            "cost_if_london": round(site_costs["London"], 4),
            "cost_if_tokyo": round(site_costs["Tokyo"], 4),
            "cost_if_mumbai": round(site_costs["Mumbai"], 4),
        })

        print(f"{fragment} -> {best_site}")
        print(f"  Cost if placed at New York: {site_costs['New York']:.4f}")
        print(f"  Cost if placed at London:   {site_costs['London']:.4f}")
        print(f"  Cost if placed at Tokyo:    {site_costs['Tokyo']:.4f}")
        print(f"  Cost if placed at Mumbai:   {site_costs['Mumbai']:.4f}")
        print(f"  => Chosen site: {best_site} (Min Cost = {best_cost:.4f})")
        print()

    allocation_df = pd.DataFrame(allocation_results)

    # Tổng chi phí của phương án Best-Fit
    total_cost = allocation_df["min_communication_cost"].sum()

    centralized_ny_cost = allocation_df["cost_if_new_york"].sum()

    savings = centralized_ny_cost - total_cost
    savings_percent = (
        (savings / centralized_ny_cost) * 100
        if centralized_ny_cost > 0 else 0
    )

    # Lưu bảng allocation_result.csv
    allocation_output_path = os.path.join(RESULTS_DIR, "allocation_result.csv")
    allocation_df.to_csv(allocation_output_path, index=False)

    # Lưu bảng cost_comparison.csv
    cost_comparison_df = pd.DataFrame([
        {
            "strategy": "Centralized Database at New York",
            "total_communication_cost": round(centralized_ny_cost, 4),
            "cost_saving_vs_centralized": 0.0,
            "cost_reduction_percent": 0.0
        },
        {
            "strategy": "Greedy Best-Fit Distributed Database",
            "total_communication_cost": round(total_cost, 4),
            "cost_saving_vs_centralized": round(savings, 4),
            "cost_reduction_percent": round(savings_percent, 2)
        }
    ])

    cost_comparison_output_path = os.path.join(RESULTS_DIR, "cost_comparison.csv")
    cost_comparison_df.to_csv(cost_comparison_output_path, index=False)

    print("-" * 90)
    print("KẾT QUẢ PHÂN BỔ CUỐI CÙNG")
    print(allocation_df[["fragment", "data_size_mb", "assigned_site", "min_communication_cost"]])

    print("\n" + "-" * 90)
    print("ĐÁNH GIÁ CHỈ SỐ THÀNH CÔNG (SUCCESS METRIC)")
    print(f"Tổng chi phí mạng nếu dùng Centralized DB tại New York: {centralized_ny_cost:.4f} cost units")
    print(f"Tổng chi phí mạng với Best-Fit Distributed DB:         {total_cost:.4f} cost units")
    print(f"Chi phí mạng tiết kiệm được:                           {savings:.4f} cost units")
    print(f"Tỷ lệ giảm chi phí:                                    {savings_percent:.2f}%")

    print("\n" + "-" * 90)
    print(f"Đã lưu bảng phân bổ tại: {allocation_output_path}")
    print(f"Đã lưu bảng so sánh chi phí tại: {cost_comparison_output_path}")

    return allocation_df, cost_comparison_df


if __name__ == "__main__":
    greedy_best_fit_allocation()