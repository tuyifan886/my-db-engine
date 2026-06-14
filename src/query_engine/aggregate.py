"""聚合函数模块"""

def aggregate_column(rows, column, func):
    """对指定列进行聚合计算"""
    values = []
    for row in rows:
        val = row.get(column)
        if val is not None and val != '':
            try:
                values.append(float(val))
            except:
                if func == 'COUNT':
                    values.append(1)

    if func == 'COUNT':
        return len(values)
    elif func == 'SUM':
        return sum(values)
    elif func == 'AVG':
        return sum(values) / len(values) if values else 0
    elif func == 'MAX':
        return max(values) if values else None
    elif func == 'MIN':
        return min(values) if values else None
    else:
        return None