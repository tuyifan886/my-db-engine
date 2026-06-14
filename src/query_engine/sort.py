"""排序模块"""

def sort_rows(rows, order_by, ascending=True):
    """对行进行排序（支持数字和字符串）"""
    if not order_by:
        return rows

    sorted_rows = rows.copy()

    def get_sort_key(row):
        val = row.get(order_by, '')
        # 尝试转换为数字进行排序
        try:
            return float(val)
        except (ValueError, TypeError):
            return str(val)

    sorted_rows.sort(key=get_sort_key, reverse=not ascending)
    return sorted_rows


def project_columns(rows, columns):
    """投影：只选择指定的列"""
    if not columns or columns == ['*']:
        return rows

    projected_rows = []
    for row in rows:
        new_row = {}
        for col in columns:
            if col in row:
                new_row[col] = row[col]
        projected_rows.append(new_row)

    return projected_rows