# Best-Fit Allocation: Global News Agency

## 1. Thông tin đề tài

**Môn học:** Cơ sở dữ liệu phân tán
**Category:** Category 1 - Fragmentation and Data Distribution
**Topic:** Topic 6 - Best-Fit Allocation: Global News Agency

Project mô phỏng bài toán phân mảnh và phân bổ dữ liệu cho một hãng tin toàn cầu. Bảng `NewsArticles` được phân mảnh ngang theo `category` thành 10 fragment và được phân bổ đến 4 site:

* New York
* London
* Tokyo
* Mumbai

Mục tiêu là giảm tổng chi phí truyền dữ liệu:

`Communication_Cost = Σ(Frequency × DataSize)`

---

## 2. Dataset

Dataset sử dụng: **News Category Dataset — Rishabh Misra**

File dataset cần đặt tại:

`data/News_Category_Dataset_v3.json`

Project chọn 10 category có số lượng bài báo lớn nhất để tạo fragment:

| Fragment | Category       |
| -------- | -------------- |
| F1       | POLITICS       |
| F2       | WELLNESS       |
| F3       | ENTERTAINMENT  |
| F4       | TRAVEL         |
| F5       | STYLE & BEAUTY |
| F6       | PARENTING      |
| F7       | HEALTHY LIVING |
| F8       | QUEER VOICES   |
| F9       | FOOD & DRINK   |
| F10      | BUSINESS       |

---

## 3. Ý tưởng chính

Project sử dụng **Primary Horizontal Fragmentation**.

Ví dụ:

`F_POLITICS = SELECT * FROM NewsArticles WHERE category = 'POLITICS';`

Sau đó dùng **Greedy Best-Fit Allocation** để chọn site phù hợp nhất cho từng fragment.

Quy ước tính cost:

* Truy cập local: `cost = 0`
* Truy cập remote: `cost = Frequency × DataSize`

---

## 4. Cấu trúc thư mục

```
global-news-best-fit-allocation/
│
├── data/
│   └── News_Category_Dataset_v3.json
│
├── fragments/
│   └── Fragment_*.jsonl
│
├── results/
│   ├── fragment_sizes.csv
│   ├── query_volume_matrix.csv
│   ├── allocation_result.csv
│   ├── cost_comparison.csv
│   └── reconstruction_result.csv
│
├── src/
│   ├── create_fragments.py
│   ├── generate_query_matrix.py
│   ├── allocation.py
│   ├── reconstruct.py
│   ├── failure_simulation.py
│   └── main.py
│
└── README.md
```

---

## 5. Mô tả file

| File                       | Chức năng                              |
| -------------------------- | -------------------------------------- |
| `create_fragments.py`      | Đọc dataset và tạo 10 fragment         |
| `generate_query_matrix.py` | Tạo Query Volume Matrix                |
| `allocation.py`             | Chạy Greedy Best-Fit Allocation        |
| `reconstruct.py`           | Tái tạo bảng toàn cục bằng `UNION ALL` |
| `failure_simulation.py`    | Mô phỏng lỗi site và lỗi mất fragment  |
| `main.py`                  | Chạy toàn bộ project                   |

---

## 6. Cách chạy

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

---

## 7. Kịch bản lỗi

### 7.1. Mumbai Site Failure

Giả lập node Mumbai bị sập. Các fragment đặt tại Mumbai sẽ không khả dụng nếu không có replication. Các node còn lại vẫn hoạt động bình thường.

### 7.2. Missing TRAVEL Fragment

Giả lập mất fragment `TRAVEL`. Khi reconstruction bằng `UNION ALL`, hệ thống phát hiện thiếu fragment và báo lỗi.






