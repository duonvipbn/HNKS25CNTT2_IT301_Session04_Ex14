"""Sinh mã xác thực theo bộ đếm cho thiết bị thanh toán MoMo tại cửa hàng (mô hình đơn giản hóa)."""


def otp_value_v1(seed, counter, mod):
    """Nhân lặp và lấy dư mỗi bước; O(counter) thời gian, O(1) bộ nhớ phụ."""
    result = 1 % mod
    base = seed % mod
    for _ in range(counter):
        result = (result * base) % mod
    return result


def otp_value_v2(seed, counter, mod):
    """Lũy thừa nhanh lặp; O(log counter) thời gian, O(1) bộ nhớ phụ."""
    result = 1 % mod
    base = seed % mod
    exponent = counter

    while exponent > 0:
        if exponent % 2 == 1:
            result = (result * base) % mod
        exponent //= 2
        if exponent > 0:
            base = (base * base) % mod
    return result


def otp_message(seed, counter, mod):
    """Kiểm tra cấu hình O(1), rồi dùng lũy thừa nhanh: O(log counter) thời gian, O(1) bộ nhớ."""
    if counter < 0:
        return "Bộ đếm không hợp lệ."
    if mod < 1 or mod > 1000000:
        return "Cấu hình thiết bị không hợp lệ."

    value = otp_value_v2(seed, counter, mod)
    return f"Mã xác thực lần {counter}: {value:06d}"


if __name__ == "__main__":
    print(otp_message(7, 3, 1000000))
    print(otp_message(123457, 10, 999983))
    print(otp_message(123457, 0, 999983))
    print(otp_message(5, 4, 1))
    print(otp_message(123457, -1, 999983))
    print(otp_message(123457, 5000, 999983))
    print(otp_message(123457, 1000000000, 999983))
