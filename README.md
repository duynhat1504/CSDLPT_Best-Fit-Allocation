# Best-Fit Allocation: Global News Agency

## 1. Thông tin đề tài

**Môn học:** Cơ sở dữ liệu phân tán
**Category:** Category 1 - Fragmentation and Data Distribution
**Topic:** Topic 6 - Best-Fit Allocation: Global News Agency

Project này mô phỏng bài toán phân mảnh và phân bổ dữ liệu trong hệ cơ sở dữ liệu phân tán cho một hãng tin toàn cầu.

Bảng dữ liệu chính là `NewsArticles`. Dữ liệu được phân mảnh ngang theo thuộc tính `category` thành 10 fragment. Sau đó, hệ thống sử dụng thuật toán **Greedy Best-Fit Allocation** để phân bổ các fragment đến 4 site:

* New York
* London
* Tokyo
* Mumbai

Mục tiêu chính là giảm tổng chi phí truyền dữ liệu qua mạng:

`Communication_Cost = Σ(Frequency × DataSize)`

Trong đó:

* `Frequency`: số lần một site truy cập một fragment trong một ngày.
* `DataSize`: kích thước vật lý của fragment.
* Truy cập local có cost = 0.
* Truy cập remote có cost = `Frequency × DataSize`.

---

## 2. Dataset sử dụng

Dataset được sử dụng là:

**News Category Dataset — Rishabh Misra**

Dataset chứa các bài báo từ HuffPost, gồm các thuộc tính chính:

| Thuộc tính          | Ý nghĩa           |
| ------------------- | ----------------- |
| `link`              | Đường dẫn bài báo |
| `headline`          | Tiêu đề bài báo   |
| `category`          | Danh mục bài báo  |
| `short_description` | Mô tả ngắn        |
| `authors`           | Tác giả           |
| `date`              | Ngày đăng         |

File dataset cần đặt tại:

```
data/News_Category_Dataset_v3.json
```

Dataset gốc có định dạng JSON Lines, vì vậy chương trình đọc bằng:

```
pandas.read_json(..., lines=True)
```

---

## 3. Chiến lược phân mảnh

Project sử dụng **Primary Horizontal Fragmentation**.

Thay vì khai báo cố định 10 category, chương trình sẽ tự động thống kê số lượng bài báo theo `category` và chọn ra 10 category có số lượng bản ghi lớn nhất.

Ví dụ logic xử lý:

```
top_10_categories = df["category"].value_counts().head(10)
```

Mỗi category được chọn sẽ tạo thành một fragment riêng.

Ví dụ:

```
F_POLITICS = SELECT *
FROM NewsArticles
WHERE category = 'POLITICS';
```

Các fragment được lưu dưới dạng file `.jsonl` trong thư mục `fragments/`.

Ví dụ:

```
fragments/Fragment_POLITICS.jsonl
fragments/Fragment_WELLNESS.jsonl
fragments/Fragment_TRAVEL.jsonl
```

Sau khi phân mảnh, chương trình tạo file:

```
results/selected_categories.csv
```

File này lưu danh sách 10 category được chọn tự động.

Chương trình cũng tạo file:

```
results/fragment_sizes.csv
```

File này lưu số dòng và kích thước vật lý của từng fragment, dùng làm `DataSize` trong công thức tính communication cost.

---

## 4. Query Volume Matrix

Project sử dụng **Query Volume Matrix** để mô phỏng số lần mỗi site truy cập từng fragment trong một ngày.

Do dataset Kaggle chỉ chứa dữ liệu bài báo, không có log truy cập thật theo từng thành phố, nên Query Volume Matrix được tạo tự động để mô phỏng access pattern trong hệ thống tin tức toàn cầu.

File `generate_query_matrix.py` đọc dữ liệu từ:

```
results/selected_categories.csv
```

Sau đó tự động tạo workload cho từng fragment.

Cách tạo workload:

* Mỗi fragment sẽ có một site truy cập chính.
* Site truy cập chính được gán luân phiên giữa New York, London, Tokyo và Mumbai.
* Site chính có frequency cao nhất.
* Các site còn lại vẫn có truy cập nhưng frequency thấp hơn.
* Fragment có nhiều dòng dữ liệu hơn có thể được gán workload lớn hơn.

Ví dụ mô hình phân bổ site chính:

| Fragment | Site truy cập chính |
| -------- | ------------------- |
| F1       | New York            |
| F2       | London              |
| F3       | Tokyo               |
| F4       | Mumbai              |
| F5       | New York            |
| F6       | London              |
| F7       | Tokyo               |
| F8       | Mumbai              |

Cách làm này giúp workload có tính phân tán và tránh việc tất cả fragment bị dồn về một site.

File kết quả:

```
results/query_volume_matrix.csv
```

---

## 5. Thuật toán Greedy Best-Fit Allocation

File `allocation.py` triển khai thuật toán **Greedy Best-Fit Allocation**.

Ý tưởng:

Với mỗi fragment, hệ thống thử đặt fragment đó vào từng site:

* New York
* London
* Tokyo
* Mumbai

Sau đó tính communication cost cho từng phương án.

Nếu site truy cập fragment đang nằm tại chính site đó:

```
cost = 0
```

Nếu site truy cập fragment từ site khác:

```
cost = Frequency × DataSize
```

Thuật toán chọn site có tổng cost nhỏ nhất cho fragment đó.

Pseudo-code:

```
For each fragment:
    best_site = None
    best_cost = infinity

    For each site:
        cost = calculate_cost(fragment, site)

        If cost < best_cost:
            best_cost = cost
            best_site = site

    assign fragment to best_site
```

Kết quả phân bổ được lưu tại:

```
results/allocation_result.csv
```

---

## 6. Baseline so sánh

Project sử dụng **Centralized Database tại New York** làm baseline.

Trong baseline này, toàn bộ 10 fragment đều được giả định lưu tại New York.

Sau đó, hệ thống so sánh:

1. **Centralized Database at New York**
2. **Greedy Best-Fit Distributed Database**

File kết quả:

```
results/cost_comparison.csv
```

Các chỉ số trong file này gồm:

| Chỉ số                       | Ý nghĩa                                     |
| ---------------------------- | ------------------------------------------- |
| `total_communication_cost`   | Tổng chi phí truyền dữ liệu                 |
| `cost_saving_vs_centralized` | Số cost units tiết kiệm được                |
| `cost_reduction_percent`     | Tỷ lệ giảm cost so với centralized baseline |

---

## 7. Reconstruction

File `reconstruct.py` kiểm tra khả năng tái tạo quan hệ toàn cục từ các fragment.

Vì project sử dụng phân mảnh ngang, thao tác tái tạo tương ứng với:

```
F1 UNION ALL F2 UNION ALL ... UNION ALL F10
```

Trong Python, thao tác này được mô phỏng bằng:

```
pandas.concat()
```

Chương trình sẽ:

1. Đọc danh sách category từ `selected_categories.csv`.
2. Đọc từng fragment trong thư mục `fragments/`.
3. Ghép các fragment lại bằng `pandas.concat()`.
4. So sánh số dòng sau khi reconstruct với tổng số dòng của các fragment.
5. Xuất kết quả kiểm tra.

File kết quả:

```
results/reconstruction_result.csv
```

Nếu số dòng khớp:

```
Reconstruction Check: PASSED
```

Nếu thiếu fragment hoặc thiếu dòng:

```
Reconstruction Check: FAILED
```

---

## 8. Kịch bản lỗi

Project mô phỏng 2 kịch bản lỗi chính.

### 8.1. Mumbai Site Failure

File `failure_simulation.py` mô phỏng việc node Mumbai bị sập.

Hệ thống sẽ:

1. Đọc `allocation_result.csv`.
2. Tìm các fragment đang được phân bổ tại Mumbai.
3. Tính số fragment bị ảnh hưởng.
4. Tính tổng số query/ngày bị ảnh hưởng.
5. Tính tỷ lệ ảnh hưởng đến availability.

Nếu hệ thống dùng non-replicated allocation, các fragment tại Mumbai sẽ tạm thời không khả dụng.

Tuy nhiên, các fragment nằm ở New York, London hoặc Tokyo vẫn tiếp tục truy cập được.

Kịch bản này chứng minh:

* Failure Isolation
* Local Autonomy
* Hạn chế của non-replicated allocation khi site bị lỗi

File kết quả:

```
results/site_failure_mumbai.csv
```

---

### 8.2. Missing Fragment / Data Corruption

Kịch bản thứ hai mô phỏng mất một fragment, ví dụ fragment `TRAVEL`.

Hệ thống sẽ:

1. Tạm thời đổi tên file fragment `TRAVEL` sang `.bak`.
2. Chạy kiểm tra reconstruction.
3. Phát hiện thiếu fragment.
4. Báo lỗi reconstruction.
5. Khôi phục lại file fragment ban đầu.

Kịch bản này chứng minh rằng nếu một fragment bị mất và không có replication, quan hệ toàn cục không thể được tái tạo đầy đủ.

Điều này liên quan đến nguyên tắc:

* Completeness Rule
* Reconstruction Correctness
* Fragment Integrity

File kết quả:

```
results/missing_fragment_travel.csv
```

---

## 9. Cấu trúc thư mục

```
global-news-best-fit-allocation/
│
├── data/
│   └── News_Category_Dataset_v3.json
│
├── fragments/
│   ├── Fragment_*.jsonl
│
├── results/
│   ├── selected_categories.csv
│   ├── fragment_sizes.csv
│   ├── query_volume_matrix.csv
│   ├── allocation_result.csv
│   ├── cost_comparison.csv
│   ├── reconstruction_log.csv
│   ├── reconstruction_result.csv
│   ├── site_failure_mumbai.csv
│   └── missing_fragment_travel.csv
│
├── src/
│   ├── create_fragments.py
│   ├── generate_query_matrix.py
│   ├── allocation.py
│   ├── reconstruct.py
│   ├── failure_simulation.py
│   └── main.py
│
├── requirements.txt
└── README.md
```

---

## 10. Mô tả các file mã nguồn

| File                       | Chức năng                                                               |
| -------------------------- | ----------------------------------------------------------------------- |
| `create_fragments.py`      | Đọc dataset, tự động lấy top 10 category, tạo fragment và tính DataSize |
| `generate_query_matrix.py` | Đọc `selected_categories.csv` và tự động tạo Query Volume Matrix        |
| `allocation.py`             | Chạy Greedy Best-Fit Allocation và so sánh với Centralized DB           |
| `reconstruct.py`           | Kiểm tra tái tạo quan hệ toàn cục bằng `UNION ALL`                      |
| `failure_simulation.py`    | Mô phỏng lỗi site và lỗi mất fragment                                   |
| `main.py`                  | Chạy toàn bộ project theo đúng quy trình                                |

---

## 11. Cài đặt môi trường

Yêu cầu:

* Python 3.10 hoặc mới hơn
* pandas

Tạo môi trường ảo nếu cần:

```
python -m venv .venv
```

Kích hoạt môi trường ảo trên Windows PowerShell:

```
.venv\Scripts\Activate.ps1
```

Cài thư viện:

```
pip install -r requirements.txt
```

Nội dung file `requirements.txt`:

```
pandas
```

---

## 12. Cách chạy project

Trước khi chạy, đặt dataset vào đúng vị trí:

```
data/News_Category_Dataset_v3.json
```

Chạy toàn bộ project:

```
python src/main.py
```

Hoặc chạy từng bước:

```
python src/create_fragments.py
python src/generate_query_matrix.py
python src/allocation.py
python src/reconstruct.py
python src/failure_simulation.py
```

Thứ tự chạy quan trọng:

1. `create_fragments.py` phải chạy trước vì tạo `selected_categories.csv` và `fragment_sizes.csv`.
2. `generate_query_matrix.py` chạy sau vì cần `selected_categories.csv`.
3. `allocator.py` chạy sau vì cần `fragment_sizes.csv` và `query_volume_matrix.csv`.
4. `reconstruct.py` chạy sau khi đã có các fragment.
5. `failure_simulation.py` chạy cuối để mô phỏng lỗi.

---

## 13. Kết quả đầu ra

Sau khi chạy thành công, thư mục `results/` sẽ chứa các file sau:

| File                          | Ý nghĩa                             |
| ----------------------------- | ----------------------------------- |
| `selected_categories.csv`     | 10 category được chọn tự động       |
| `fragment_sizes.csv`          | Số dòng và kích thước từng fragment |
| `query_volume_matrix.csv`     | Ma trận tần suất truy vấn           |
| `allocation_result.csv`       | Kết quả phân bổ fragment đến site   |
| `cost_comparison.csv`         | So sánh Best-Fit với Centralized DB |
| `reconstruction_log.csv`      | Log quá trình đọc các fragment      |
| `reconstruction_result.csv`   | Kết quả kiểm tra reconstruction     |
| `site_failure_mumbai.csv`     | Kết quả mô phỏng Mumbai bị sập      |
| `missing_fragment_travel.csv` | Kết quả mô phỏng mất fragment       |

---

## 14. Chỉ số đánh giá

Project sử dụng các chỉ số sau:

### 14.1. Total Communication Cost

Tổng chi phí truyền dữ liệu qua mạng:

```
Communication_Cost = Σ(Frequency × DataSize)
```

### 14.2. Cost Reduction Percentage

Tỷ lệ giảm chi phí so với Centralized Database tại New York:

```
Cost_Reduction = (Centralized_Cost - Best_Fit_Cost) / Centralized_Cost × 100%
```

### 14.3. Reconstruction Check

Kiểm tra số dòng sau khi tái tạo có khớp với tổng số dòng của các fragment hay không.

```
Expected Rows = Actual Reconstructed Rows
```

### 14.4. Availability Impact

Trong kịch bản site failure, hệ thống đo:

* Số fragment bị ảnh hưởng
* Tổng query/ngày bị ảnh hưởng
* Tỷ lệ ảnh hưởng availability

---

