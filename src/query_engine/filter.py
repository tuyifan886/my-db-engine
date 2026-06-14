"""条件过滤模块"""

def to_number(value):
    """尝试将值转换为数字"""
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return value
    try:
        return int(value)
    except (ValueError, TypeError):
        try:
            return float(value)
        except (ValueError, TypeError):
            return value


def compare_values(left, right, op):
    """比较两个值"""
    left = to_number(left)
    right = to_number(right)

    if left is None or right is None:
        return False

    # 类型统一
    if isinstance(left, (int, float)) and isinstance(right, (int, float)):
        if op == '=':
            return left == right
        elif op == '!=':
            return left != right
        elif op == '>':
            return left > right
        elif op == '<':
            return left < right
        elif op == '>=':
            return left >= right
        elif op == '<=':
            return left <= right
    else:
        left = str(left)
        right = str(right)
        if op == '=':
            return left == right
        elif op == '!=':
            return left != right
        elif op == '>':
            return left > right
        elif op == '<':
            return left < right
        elif op == '>=':
            return left >= right
        elif op == '<=':
            return left <= right

    return False


def evaluate_condition(row, condition):
    """评估一行数据是否满足条件"""
    if condition is None:
        return True

    # 如果是元组且长度为3，检查是否是复合条件
    if isinstance(condition, tuple) and len(condition) == 3:
        # 检查是否是 AND/OR 复合条件
        if condition[0] in ('AND', 'OR'):
            op, left, right = condition
            left_result = evaluate_condition(row, left)
            right_result = evaluate_condition(row, right)
            if op == 'AND':
                return left_result and right_result
            else:  # OR
                return left_result or right_result
        else:
            # 简单条件 (col, op, value)
            col, op, value = condition
            row_value = row.get(col)
            return compare_values(row_value, value, op)

    return True


def filter_rows(table, where_condition):
    """根据条件过滤行"""
    if where_condition is None:
        return table.rows

    filtered_rows = []
    for row in table.rows:
        if evaluate_condition(row, where_condition):
            filtered_rows.append(row)

    return filtered_rows