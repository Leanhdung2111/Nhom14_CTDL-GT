import pandas as pd

# Giả sử bạn đã có biến 'instance' từ hàm make_real_world_instance()
def in_ma_tran_khoang_cach(instance):
    # Tạo danh sách tên các điểm để làm tiêu đề hàng/cột
    names = ['G'] + [f'C{i}' for i in instance.customers]
    n = len(names)
    
    # Chuyển đổi dữ liệu từ dictionary dist_matrix sang mảng 2 chiều
    matrix_data = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            matrix_data[i][j] = instance.dist_matrix.get((i, j), 0.0)
            
    # Sử dụng pandas để tạo bảng đẹp
    df = pd.DataFrame(matrix_data, index=names, columns=names)
    
    print("MA TRẬN KHOẢNG CÁCH THỰC TẾ (km) - DỮ LIỆU BALI")
    print("-" * 60)
    print(df)
    print("-" * 60)
    return df

# Thực thi lệnh in
df_ket_qua = in_ma_tran_khoang_cach(instance)