"""Bảng test cho hàm lọc hàng sắp hết trên KiotViet, và công cụ đánh giá một bảng test."""

GROUPS = ["rỗng", "một phần tử", "có trùng", "đã xếp hoặc đảo ngược", "không tồn tại"]


def low_stock(stock, threshold):
    """Có sẵn. Bản đúng: list mã hàng có tồn nhỏ hơn threshold, theo mã tăng dần; stock là list (mã, tồn)."""
    return sorted(code for code, quantity in stock if quantity < threshold)


def low_stock_v1(stock, threshold):
    """Có sẵn. Bản lỗi 1."""
    return sorted(code for code, quantity in stock if quantity <= threshold)


def low_stock_v2(stock, threshold):
    """Có sẵn. Bản lỗi 2."""
    return [code for code, quantity in stock if quantity < threshold]


def low_stock_v3(stock, threshold):
    """Có sẵn. Bản lỗi 3."""
    if min(quantity for code, quantity in stock) >= threshold:
        return []
    return sorted(code for code, quantity in stock if quantity < threshold)


def low_stock_v4(stock, threshold):
    """Có sẵn. Bản lỗi 4."""
    return sorted(code for code, quantity in stock if 0 < quantity < threshold)


BUGGY = [low_stock_v1, low_stock_v2, low_stock_v3, low_stock_v4]
WEAK = [(([("SP01", 2), ("SP02", 9)], 5), ["SP01"]), (([("SP01", 1), ("SP02", 3), ("SP03", 8)], 4), ["SP01", "SP02"])]

CASES = [
    # Dòng 1 — rỗng; bắt bản lỗi 3 (min() trên stock rỗng báo ValueError).
    (([], 5), []),
    # Dòng 2 — một phần tử; dữ liệu hợp lệ cơ bản, không bắt bản lỗi nào.
    (([("SP01", 1)], 5), ["SP01"]),
    # Dòng 3 — không tồn tại (mã SP02 đúng bằng ngưỡng 5); bắt bản lỗi 1 (dùng <=).
    (([("SP02", 5), ("SP01", 6), ("SP03", 7)], 5), []),
    # Dòng 4 — có trùng (cùng tồn 0) và đã xếp/đảo ngược (SP02 > SP01);
    # bắt bản lỗi 2 (không sắp xếp) và bản lỗi 4 (bỏ sót tồn 0).
    (([("SP02", 0), ("SP01", 0)], 5), ["SP01", "SP02"]),
    # Dòng 5 — không thuộc nhóm nào (mã chưa xếp, tồn không trùng), bổ sung dữ liệu
    # có tồn 0, đúng ngưỡng và mã lộn xộn; bắt bản lỗi 1, 2 và 4 (dự phòng).
    (([("SP02", 4), ("SP01", 1), ("SP03", 5), ("SP04", 0)], 5), ["SP01", "SP02", "SP04"]),
]


def groups_of(case):
    """Các nhóm biên mà một dòng ((stock, threshold), expected) thuộc về, theo thứ tự của GROUPS."""
    (stock, _threshold), expected = case
    codes = [code for code, _quantity in stock]
    quantities = [quantity for _code, quantity in stock]
    found = {
        "rỗng": len(stock) == 0,
        "một phần tử": len(stock) == 1,
        "có trùng": len(set(quantities)) < len(quantities),
        "đã xếp hoặc đảo ngược": len(stock) >= 2
        and (codes == sorted(codes) or codes == sorted(codes, reverse=True)),
        "không tồn tại": len(stock) > 0 and len(expected) == 0,
    }
    return [group for group in GROUPS if found[group]]


def missing_groups(cases):
    """Các nhóm biên chưa có dòng nào trong bảng, theo thứ tự của GROUPS."""
    present = set()
    for case in cases:
        present.update(groups_of(case))
    return [group for group in GROUPS if group not in present]


def first_kill(cases, func):
    """Số thứ tự (từ 1) của dòng đầu tiên làm func trả khác kết quả mong đợi hoặc báo lỗi; không có thì None."""
    for index, ((stock, threshold), expected) in enumerate(cases, start=1):
        stock_copy = list(stock)
        try:
            result = func(stock_copy, threshold)
        except Exception:
            return index
        if result != expected:
            return index
    return None


def table_report(cases, reference, buggy):
    """Các dòng đánh giá bảng test: bản đúng, nhóm còn thiếu, từng bản lỗi bị bắt ở dòng nào."""
    reference_kill = first_kill(cases, reference)
    if reference_kill is None:
        reference_line = f"{len(cases)} dòng, bản đúng: đạt cả"
    else:
        reference_line = f"{len(cases)} dòng, bản đúng: sai ở dòng {reference_kill}"
    missing = missing_groups(cases)
    missing_line = "nhóm còn thiếu: " + ("không" if not missing else ", ".join(missing))
    lines = [reference_line, missing_line]
    for number, func in enumerate(buggy, start=1):
        kill = first_kill(cases, func)
        if kill is None:
            lines.append(f"bản lỗi {number}: LỌT")
        else:
            lines.append(f"bản lỗi {number}: bị bắt ở dòng {kill}")
    return lines


if __name__ == "__main__":
    print("Bảng của đồng nghiệp:")
    for line in table_report(WEAK, low_stock, BUGGY):
        print(" ", line)
    print("Bảng của bạn:")
    for line in table_report(CASES, low_stock, BUGGY):
        print(" ", line)
