"""主程序入口"""

import os
import time
import sys
from src.storage.row_store import read_csv
from src.query_engine.executor import Executor
from src.query_engine.index import create_index, query_with_index, query_without_index
from src.storage.column_store import compare_performance
from src.query_engine.nl_parser import NaturalLanguageParser

# 添加项目根目录到系统路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def print_table(rows, title="查询结果"):
    """打印表格"""
    if not rows:
        print("没有找到结果")
        return

    print(f"\n{title} (共 {len(rows)} 行)")
    print("-" * 50)

    columns = list(rows[0].keys())

    # 打印表头
    header = " | ".join(columns)
    print(header)
    print("-" * len(header))

    # 打印数据（只显示前20行，避免刷屏）
    for i, row in enumerate(rows):
        if i >= 20:
            print(f"... 还有 {len(rows) - 20} 行未显示")
            break
        line = " | ".join(str(row.get(col, '')) for col in columns)
        print(line)

    print("-" * 50)


def main():
    # 获取项目根目录
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_file = os.path.join(project_root, "data", "large.csv")

    print("=== 轻量级数据库引擎 ===\n")

    if not os.path.exists(data_file):
        print(f"错误: 找不到数据文件 {data_file}")
        print("请先运行 data/generate_data.py 生成测试数据")
        return

    print(f"加载数据文件: {data_file}")
    table = read_csv(data_file)
    print(f"加载成功: {len(table.rows)} 行, {len(table.columns)} 列\n")

    executor = Executor()
    executor.load_table(table)

    while True:
        print("\n请选择模式:")
        print("1. SQL 查询模式")
        print("2. 索引性能实验")
        print("3. 列式存储性能实验")
        print("4. 自然语言查询模式")
        print("5. 退出")

        choice = input("请输入选择 (1-5): ").strip()

        if choice == "1":
            print("\nSQL 查询模式（输入 exit 返回主菜单）")
            print("示例: SELECT * FROM " + table.name)
            print("示例: SELECT name, age FROM " + table.name + " WHERE age > 20")
            print("示例: SELECT * FROM " + table.name + " ORDER BY score DESC")
            print("示例: SELECT COUNT(*) FROM " + table.name)
            print("示例: SELECT AVG(score) FROM " + table.name + " WHERE age > 20")

            while True:
                sql = input("\nSQL> ").strip()
                if sql.lower() == 'exit':
                    break
                if not sql:
                    continue

                try:
                    # 替换表名为实际的表名
                    sql = sql.replace("FROM large", f"FROM {table.name}")
                    result = executor.execute(sql)
                    print_table(result.rows)
                except Exception as e:
                    print(f"错误: {e}")

        elif choice == "2":
            print("\n=== 哈希索引性能实验 ===\n")
            test_column = table.columns[0]
            print(f"测试列: {test_column}")

            if not table.rows:
                print("表为空")
                continue

            test_value = table.rows[0].get(test_column)
            print(f"测试值: {test_value}\n")

            # 不使用索引
            print("1. 不使用索引（全表扫描）...")
            start = time.time()
            results1 = query_without_index(table, test_column, test_value)
            time1 = time.time() - start
            print(f"   找到 {len(results1)} 行，耗时: {time1:.4f} 秒")

            # 使用索引
            print("\n2. 创建哈希索引...")
            start = time.time()
            index = create_index(table, test_column)
            create_time = time.time() - start
            print(f"   创建耗时: {create_time:.4f} 秒")
            print(f"   索引大小: {len(index.index)} 个键")

            print("\n3. 使用索引查询...")
            start = time.time()
            results2 = query_with_index(table, index, test_column, test_value)
            time2 = time.time() - start
            print(f"   找到 {len(results2)} 行，耗时: {time2:.4f} 秒")

            print("\n=== 性能对比 ===")
            print(f"无索引: {time1:.4f} 秒")
            print(f"有索引: {time2:.4f} 秒")
            print(f"性能提升: {time1/time2:.2f} 倍")

            input("\n按回车键继续...")

        elif choice == "3":
            print("\n=== 列式存储性能对比实验 ===\n")
            compare_performance(data_file)
            input("\n按回车键继续...")

        elif choice == "4":
            print("\n=== 自然语言查询模式 ===\n")
            print("输入自然语言问题，系统自动转换为 SQL 并执行")
            print("示例: 查询分数大于85的学生")
            print("示例: 平均分是多少")
            print("示例: 按分数从高到低排序")
            print("示例: 年龄大于20的学生")
            print("输入 'exit' 返回主菜单\n")


            parser = NaturalLanguageParser()  # 使用规则匹配模式

            while True:
                question = input("\n[自然语言]> ").strip()
                if question.lower() == 'exit':
                    break
                if not question:
                    continue

                try:
                    # 转换为 SQL
                    sql = parser.parse_to_sql(question, table.name, table.columns)
                    print(f"生成的 SQL: {sql}")

                    # 执行 SQL
                    result = executor.execute(sql)
                    print_table(result.rows)
                except Exception as e:
                    print(f"错误: {e}")

        elif choice == "5":
            print("再见！")
            break
        else:
            print("无效选择，请重新输入")


if __name__ == "__main__":
    main()