"""列式存储实现"""

import os
import pickle
import time
from .row_store import Table, read_csv


class ColumnStore:
    """列式存储"""

    def __init__(self, table_name, base_dir="data/column_store"):
        self.table_name = table_name
        self.base_dir = base_dir
        self.table_dir = os.path.join(base_dir, table_name)
        os.makedirs(self.table_dir, exist_ok=True)

    def write_table(self, table):
        """将 Table 写入列式存储"""
        # 为每一列创建一个文件
        for col_name in table.columns:
            # 提取该列的所有数据
            col_data = [row.get(col_name, '') for row in table.rows]

            # 保存到文件
            col_file = os.path.join(self.table_dir, f"{col_name}.col")
            with open(col_file, 'wb') as f:
                pickle.dump(col_data, f)

        # 保存元数据
        meta = {
            'columns': table.columns,
            'num_rows': len(table.rows),
            'table_name': table.name
        }
        meta_file = os.path.join(self.table_dir, "_meta.pkl")
        with open(meta_file, 'wb') as f:
            pickle.dump(meta, f)

        print(f"✓ 列式存储写入完成: {len(table.columns)} 列, {len(table.rows)} 行")

    def read_column(self, column_name):
        """读取单列数据"""
        col_file = os.path.join(self.table_dir, f"{column_name}.col")
        if not os.path.exists(col_file):
            raise ValueError(f"列不存在: {column_name}")

        with open(col_file, 'rb') as f:
            return pickle.load(f)

    def read_table(self):
        """从列式存储重建整个表"""
        meta_file = os.path.join(self.table_dir, "_meta.pkl")
        if not os.path.exists(meta_file):
            raise ValueError(f"表不存在: {self.table_name}")

        with open(meta_file, 'rb') as f:
            meta = pickle.load(f)

        # 读取所有列
        rows = []
        num_rows = meta['num_rows']
        for i in range(num_rows):
            row = {}
            for col in meta['columns']:
                col_data = self.read_column(col)
                row[col] = col_data[i] if i < len(col_data) else None
            rows.append(row)

        return Table(meta['table_name'], meta['columns'], rows)

    def aggregate_column_only(self, column_name, func):
        """
        列式聚合：只读取需要的列进行计算
        这是列式存储的优势所在
        """
        col_data = self.read_column(column_name)

        # 转换为数字
        numeric_data = []
        for val in col_data:
            try:
                numeric_data.append(float(val))
            except:
                pass

        if func == 'COUNT':
            return len(numeric_data)
        elif func == 'SUM':
            return sum(numeric_data)
        elif func == 'AVG':
            return sum(numeric_data) / len(numeric_data) if numeric_data else 0
        elif func == 'MAX':
            return max(numeric_data) if numeric_data else None
        elif func == 'MIN':
            return min(numeric_data) if numeric_data else None
        else:
            return None


def compare_performance(csv_file):
    """
    对比行式存储和列式存储的性能
    """
    print("\n" + "=" * 60)
    print("列式存储 vs 行式存储 性能对比实验")
    print("=" * 60)

    # 加载原始数据
    print("\n1. 加载原始 CSV 数据...")
    table = read_csv(csv_file)
    print(f"   表名: {table.name}, 行数: {len(table.rows)}, 列数: {len(table.columns)}")

    # ========== 测试1: 聚合查询 (AVG) ==========
    print("\n" + "-" * 40)
    print("测试1: 聚合查询 AVG(score)")
    print("-" * 40)

    # 行式存储聚合查询
    start = time.time()
    scores_row = []
    for row in table.rows:
        try:
            scores_row.append(float(row.get('score', 0)))
        except:
            pass
    avg_row = sum(scores_row) / len(scores_row) if scores_row else 0
    row_time_avg = time.time() - start
    print(f"   行式存储 AVG(score) = {avg_row:.2f}")
    print(f"   耗时: {row_time_avg:.6f} 秒")

    # 列式存储聚合查询
    col_store = ColumnStore(table.name)

    start = time.time()
    # 先写入列式存储（只需一次）
    col_store.write_table(table)
    write_time = time.time() - start
    print(f"   列式存储写入耗时: {write_time:.6f} 秒")

    start = time.time()
    avg_col = col_store.aggregate_column_only('score', 'AVG')
    col_time_avg = time.time() - start
    print(f"   列式存储 AVG(score) = {avg_col:.2f}")
    print(f"   耗时: {col_time_avg:.6f} 秒")

    # ========== 测试2: 聚合查询 (SUM) ==========
    print("\n" + "-" * 40)
    print("测试2: 聚合查询 SUM(age)")
    print("-" * 40)

    # 行式存储
    start = time.time()
    ages_row = []
    for row in table.rows:
        try:
            ages_row.append(float(row.get('age', 0)))
        except:
            pass
    sum_row = sum(ages_row)
    row_time_sum = time.time() - start
    print(f"   行式存储 SUM(age) = {sum_row:.0f}")
    print(f"   耗时: {row_time_sum:.6f} 秒")

    # 列式存储
    start = time.time()
    sum_col = col_store.aggregate_column_only('age', 'SUM')
    col_time_sum = time.time() - start
    print(f"   列式存储 SUM(age) = {sum_col:.0f}")
    print(f"   耗时: {col_time_sum:.6f} 秒")

    # ========== 测试3: 全行读取 ==========
    print("\n" + "-" * 40)
    print("测试3: 全行读取（读取所有列）")
    print("-" * 40)

    # 行式存储（直接有 rows，不需要读）
    print(f"   行式存储: 数据已在内存中")

    # 列式存储重建整表
    start = time.time()
    reconstructed = col_store.read_table()
    col_time_full = time.time() - start
    print(f"   列式存储重建耗时: {col_time_full:.6f} 秒")

    # ========== 性能汇总 ==========
    print("\n" + "=" * 60)
    print("性能对比汇总")
    print("=" * 60)
    print(f"{'测试场景':<25} {'行式存储':<15} {'列式存储':<15} {'列存提升':<10}")
    print("-" * 65)
    print(f"{'AVG(score) 聚合查询':<25} {row_time_avg:.6f}秒{'':<7} {col_time_avg:.6f}秒{'':<7} {row_time_avg/col_time_avg:.2f}x")
    print(f"{'SUM(age) 聚合查询':<25} {row_time_sum:.6f}秒{'':<7} {col_time_sum:.6f}秒{'':<7} {row_time_sum/col_time_sum:.2f}x")
    print(f"{'全行读取':<25} {'已加载':<15} {col_time_full:.6f}秒{'':<7} {'-'}")

    print("\n" + "=" * 60)
    print("结论分析")
    print("=" * 60)
    print("1. 列式存储在聚合查询上性能更优，因为只需读取需要的列")
    print("2. 列式存储的写入需要一次转换开销，但之后查询更快")
    print("3. 全行读取场景下列式存储需要重建整表，性能不如行式")
    print("4. 适合场景：宽表 + 只查询少数列 + 聚合分析")

    input("\n按回车键返回主菜单...")