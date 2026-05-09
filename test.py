import math
import json
import networkx as nx
import matplotlib.pyplot as plt
from dataclasses import dataclass
from matplotlib.lines import Line2D

# 1. Định nghĩa cấu trúc dữ liệu cho bài toán VRP
@dataclass
class VRPInstance:
    depot: int              
    customers: list[int]    
    dist_matrix: dict[tuple, float] 
    demand: dict[int, int] 
    vehicle_capacity: int

# 2. Hàm nạp dữ liệu từ file JSON (VRP.json)
def make_real_world_instance_from_json(json_file_path='VRP.json'):
    try:
        with open(json_file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        depot = 0
        customers = [int(k) for k in data['demand'].keys() if int(k) != 0]
        vehicle_capacity = data['capacity']
        
        # Chuyển đổi keys của demand sang int
        demand = {int(k): v for k, v in data['demand'].items()}
        
        # Tạo ma trận khoảng cách từ dữ liệu 'routes'
        dist_matrix = {}
        
        # Khởi tạo ma trận đường chéo bằng 0
        max_node = 0
        for key in data['routes'].keys():
            u, v = map(int, key.strip('()').split(','))
            if u > max_node: max_node = u
            if v > max_node: max_node = v
        
        for i in range(max_node + 1):
            dist_matrix[(i, i)] = 0.0

        for key, distance in data['routes'].items():
            # key có dạng "(0, 1)" -> chuyển thành tuple (0, 1)
            try:
                # Phân tách string để lấy u, v
                u, v = map(int, key.strip('()').split(','))
                dist_matrix[(u, v)] = float(distance)
                # Đảm bảo tính đối xứng
                dist_matrix[(v, u)] = float(distance)
            except ValueError:
                print(f"Bỏ qua khoảng cách không hợp lệ cho key: {key}")

        return VRPInstance(depot, customers, dist_matrix, demand, vehicle_capacity)
    except FileNotFoundError:
        print(f"Không tìm thấy file {json_file_path}. Vui lòng kiểm tra lại đường dẫn.")
        return None

# 3. Thuật toán Greedy Nearest Neighbor cho CVRP
def nearest_neighbor_vrp(instance):
    unserved = set(instance.customers)
    routes = []

    while unserved:
        current = instance.depot
        remaining_capacity = instance.vehicle_capacity
        route = [instance.depot]
        
        while True:
            # Lọc khách hàng có thể phục vụ
            feasible_customers = [
                customer for customer in unserved
                if instance.demand[customer] <= remaining_capacity
            ]
            
            if not feasible_customers:
                break

            # Chọn khách hàng gần nhất
            next_customer = min(
                feasible_customers,
                key=lambda customer: instance.dist_matrix[(current, customer)]
            )

            # Cập nhật lộ trình và tải trọng
            route.append(next_customer)
            unserved.remove(next_customer)
            remaining_capacity -= instance.demand[next_customer]
            current = next_customer

        route.append(instance.depot)
        routes.append(route)

    return routes

# 4. Hàm kiểm chứng tính hợp lệ của lời giải (Validate)
def validate_vrp_solution(instance, routes):
    visited = []
    errors = []
    
    for i, route in enumerate(routes):
        # Kiểm tra điểm đầu/cuối
        if route[0] != instance.depot or route[-1] != instance.depot:
            errors.append(f"Xe {i+1}: Lộ trình phải bắt đầu và kết thúc tại kho.")
        
        # Kiểm tra tải trọng
        load = sum(instance.demand[node] for node in route)
        if load > instance.vehicle_capacity:
            errors.append(f"Xe {i+1} quá tải: {load}/{instance.vehicle_capacity}")
        
        # Thêm khách hàng đã phục vụ (bỏ qua depot)
        visited.extend([node for node in route if node != instance.depot])

    # Kiểm tra bỏ sót hoặc trùng khách hàng
    if set(visited) != set(instance.customers):
        errors.append("Thiếu hoặc trùng khách hàng.")
        
    return len(errors) == 0, errors

# 5. Hàm tính toán và in kết quả
def calculate_and_print_results(instance, routes):
    print("--- KẾT QUẢ THỰC NGHIỆM VRP (BALI) ---")
    total_dist = 0
    total_cartons = sum(instance.demand[c] for c in instance.customers)
    original_dist = 327.60  # Quãng đường hệ thống cũ từ Table 1

    for i, route in enumerate(routes, start=1):
        dist = sum(instance.dist_matrix[(route[j], route[j+1])] for j in range(len(route)-1))
        total_dist += dist
        load = sum(instance.demand[n] for n in route)
        path_str = " -> ".join([f"C{n}" if n != 0 else "G" for n in route])
        print(f"Xe {i}: {path_str} (QĐ: {dist:.2f} km, Tải: {load}/{instance.vehicle_capacity})")
    
    improvement = ((original_dist - total_dist) / original_dist) * 100
    print("-" * 40)
    print(f"Tổng quãng đường tối ưu: {total_dist:.2f} km")
    print(f"Tổng quãng đường ban đầu: {original_dist} km")
    print(f"Hiệu quả tiết kiệm: {total_dist - original_dist:.2f} km ({improvement:.2f}%)")
    print(f"Trạng thái hợp lệ: {'✅ Hợp lệ' if validate_vrp_solution(instance, routes)[0] else '❌ Lỗi'}")
    return total_dist, original_dist, total_cartons

# 6. Chạy và vẽ biểu đồ tập trung
def run_and_plot():
    instance = make_real_world_instance_from_json('VRP.json')
    if not instance: return

    routes = nearest_neighbor_vrp(instance)
    total_dist, original_dist, total_cartons = calculate_and_print_results(instance, routes)
    
    # 7. KHỞI TẠO FIGURE CHO 3 SUBPLOTS
    fig = plt.figure(figsize=(24, 8)) # Tăng chiều rộng figure
    
    # Grid layout: 1 hàng, 3 cột
    # ax1 = Map, ax2 = Sức chứa, ax3 = Bar chart so sánh (thay thế Pie chart)
    ax1 = plt.subplot2grid((1, 3), (0, 0))
    ax2 = plt.subplot2grid((1, 3), (0, 1))
    ax3 = plt.subplot2grid((1, 3), (0, 2))

    # --- PART 1: Sơ đồ Lộ trình (Map) trên ax1 ---
    G = nx.DiGraph()
    colors = ['#E6194B', '#3CB44B', '#4363D8', '#F58231']
    pos = nx.circular_layout(sorted(instance.customers))
    pos[0] = [0, 0] # Kho G ở tâm

    for idx, route in enumerate(routes):
        edges = [(route[j], route[j+1]) for j in range(len(route)-1)]
        G.add_edges_from(edges)
        nx.draw_networkx_edges(G, pos, edgelist=edges, ax=ax1, edge_color=colors[idx%4], 
                               width=2, arrowsize=20, connectionstyle="arc3,rad=0.12")

    node_colors = ['red' if n==0 else '#3498DB' for n in G.nodes()]
    nx.draw_networkx_nodes(G, pos, ax=ax1, node_size=800, node_color=node_colors)
    nx.draw_networkx_labels(G, pos, ax=ax1, labels={n: f"C{n}" if n!=0 else "G" for n in G.nodes()}, 
                           font_color='white', font_weight='bold')
    ax1.set_title("Sơ đồ Lộ trình Tối ưu (Map)", fontsize=14, fontweight='bold')
    ax1.axis('off')

    # --- PART 2: Biểu đồ Sức chứa Xe (Capacity) trên ax2 ---
    loads = [sum(instance.demand[n] for n in r) for r in routes]
    labels_capacity = [f'Xe {i}' for i in range(1, len(routes)+1)]
    y_pos = range(len(labels_capacity))

    bars_cap = ax2.bar(y_pos, loads, color=colors, edgecolor='black', width=0.6)
    for bar, load in zip(bars_cap, loads):
        height = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width() / 2, height + 5, f'{load}/{instance.vehicle_capacity}', 
                 ha='center', va='bottom', fontsize=10, fontweight='bold')
    
    ax2.axhline(y=instance.vehicle_capacity, color='r', linestyle='--', label=f'Tải trọng tối đa ({instance.vehicle_capacity})')
    ax2.set_xticks(y_pos)
    ax2.set_xticklabels(labels_capacity, fontsize=11, fontweight='bold')
    ax2.set_ylabel('Nhu cầu (thùng/cartons)', fontsize=11, fontweight='bold')
    ax2.set_ylim(0, instance.vehicle_capacity + 50)
    ax2.set_title(f"Sức chứa các xe Isuzu Traga\n(Tổng hàng: {total_cartons} thùng)", fontsize=14, fontweight='bold')
    ax2.grid(axis='y', linestyle='--', alpha=0.5)
    ax2.legend()

    # --- PART 3: Biểu đồ So sánh Hiệu quả (Bar chart thay thế Pie chart) trên ax3 ---
    labels_comp = ['Hệ thống cũ của Công ty', 'Kết quả tối ưu (Nearest Neighbor)']
    values_comp = [original_dist, total_dist]
    colors_comp = ['#FF4136', '#2ECC40'] # Đỏ cho hệ thống cũ, Xanh lá cho kết quả mới
    y_pos_comp = range(len(labels_comp))

    bars_comp = ax3.bar(y_pos_comp, values_comp, color=colors_comp, width=0.5, edgecolor='black')
    for bar, value in zip(bars_comp, values_comp):
        height = bar.get_height()
        ax3.text(bar.get_x() + bar.get_width() / 2, height + 10, f'{value:.2f} km', 
                 ha='center', va='bottom', fontsize=12, fontweight='bold')
    
    ax3.set_xticks(y_pos_comp)
    ax3.set_xticklabels(labels_comp, fontsize=11, fontweight='bold')
    ax3.set_ylabel('Tổng quãng đường di chuyển (km)', fontsize=11, fontweight='bold')
    ax3.set_ylim(0, 400) # Tùy chỉnh trục Y để hiển thị rõ
    ax3.set_title('SO SÁNH HIỆU QUẢ CẢI THIỆN LỘ TRÌNH', fontsize=14, fontweight='bold', pad=15)
    ax3.grid(axis='y', linestyle='--', alpha=0.5)

    # Thêm text hiển thị phần trăm tiết kiệm
    improvement_comp = ((original_dist - total_dist) / original_dist) * 100
    text_saving = f"Tiết kiệm được: {original_dist - total_dist:.2f} km\nHiệu quả giảm chi phí: {improvement_comp:.2f}%"
    plt.figtext(0.85, 0.05, text_saving, ha="center", fontsize=12, 
                bbox={"facecolor":"white", "alpha":0.8, "edgecolor":"#2ECC40", "pad":10})

    plt.tight_layout(rect=[0, 0.1, 1, 1]) # Chỉnh lề để text_saving không bị đè
    plt.savefig('combined_vrp_results_bar_chart.png') # Lưu file ảnh mới
    plt.show()

if __name__ == "__main__":
    run_and_plot()