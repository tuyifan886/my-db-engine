"""行式存储 - CSV 文件读写"""

class Table:
    """存储表数据"""
    def __init__(self, name, columns, rows):
        self.name = name
        self.columns = columns
        self.rows = rows

    def __len__(self):
        return len(self.rows)

    def __repr__(self):
        return f"Table({self.name}, {len(self.rows)} rows, {len(self.columns)} columns)"


def to_number(val):
    """强制将字符串转换为数字"""
    if isinstance(val, (int, float)):
        return val
    try:
        return int(val)
    except:
        try:
            return float(val)
        except:
            return val


def read_csv(filepath):
    """读取 CSV 文件，返回 Table 对象"""
    rows = []
    columns = []

    with open(filepath, 'r', encoding='utf-8') as f:
        first_line = f.readline().strip()
        columns = first_line.split(',')

        for line in f:
            line = line.strip()
            if not line:
                continue

            values = line.split(',')
            row = {}
            for i, col in enumerate(columns):
                if i < len(values):
                    val = values[i]
                    # 对 score 和 age 列强制转换为数字
                    if col in ['score', 'age', 'id']:
                        val = to_number(val)
                    row[col] = val
                else:
                    row[col] = None
            rows.append(row)

    import os
    table_name = os.path.basename(filepath).replace('.csv', '')

    return Table(table_name, columns, rows)


def write_csv(table, filepath):
    """将 Table 对象写入 CSV 文件"""
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(','.join(table.columns) + '\n')
        for row in table.rows:
            values = [str(row.get(col, '')) for col in table.columns]
            f.write(','.join(values) + '\n')