"""查询执行器"""

from .filter import filter_rows
from .sort import sort_rows, project_columns
from .parser import parse_sql
from .aggregate import aggregate_column


class Executor:
    def __init__(self):
        self.tables = {}

    def load_table(self, table):
        self.tables[table.name] = table

    def execute(self, sql):
        query = parse_sql(sql)

        if query.table_name not in self.tables:
            raise ValueError(f"表不存在: {query.table_name}")
        table = self.tables[query.table_name]

        # 过滤
        filtered_rows = filter_rows(table, query.where_condition)

        # 创建一个临时对象来存储结果
        class ResultTable:
            pass

        result = ResultTable()

        # 检查是否是聚合查询（SELECT COUNT(*) 等）
        is_aggregate = False
        aggregate_col = None
        aggregate_func = None

        # 检查 select_columns 中是否有聚合函数
        if query.select_columns != ['*']:
            for col in query.select_columns:
                col_upper = col.upper()
                for func in ['COUNT', 'SUM', 'AVG', 'MAX', 'MIN']:
                    if col_upper.startswith(func + '(') or col_upper.startswith(func + '('):
                        is_aggregate = True
                        # 提取列名
                        inner = col[col.index('(')+1:col.rindex(')')]
                        if inner == '*':
                            aggregate_col = None
                        else:
                            aggregate_col = inner
                        aggregate_func = func
                        break

        if is_aggregate and aggregate_func:
            # 执行聚合查询
            if aggregate_col is None:
                # COUNT(*)
                value = len(filtered_rows)
            else:
                value = aggregate_column(filtered_rows, aggregate_col, aggregate_func)

            result.rows = [{f"{aggregate_func}({aggregate_col or '*'})": value}]
        else:
            # 普通查询
            result.rows = filtered_rows

            # 排序
            if query.order_by:
                result.rows = sort_rows(result.rows, query.order_by, query.order_asc)

            # 投影
            if query.select_columns != ['*']:
                result.rows = project_columns(result.rows, query.select_columns)

        return result