"""简化的 SQL 解析器"""

import re


class SQLQuery:
    """存储解析后的 SQL 查询"""
    def __init__(self):
        self.select_columns = []
        self.table_name = None
        self.where_condition = None
        self.order_by = None
        self.order_asc = True


def parse_condition(condition_str):
    """
    解析条件字符串，支持 AND/OR 和括号
    """
    condition_str = condition_str.strip()

    # 去除最外层的括号
    while condition_str.startswith('(') and condition_str.endswith(')'):
        depth = 0
        is_outer = True
        for i, ch in enumerate(condition_str):
            if ch == '(':
                depth += 1
            elif ch == ')':
                depth -= 1
            if depth == 0 and i < len(condition_str) - 1:
                is_outer = False
                break
        if is_outer:
            condition_str = condition_str[1:-1].strip()
        else:
            break

    # 先处理 OR
    depth = 0
    or_pos = -1
    for i, ch in enumerate(condition_str):
        if ch == '(':
            depth += 1
        elif ch == ')':
            depth -= 1
        elif depth == 0 and i + 3 <= len(condition_str):
            if condition_str[i:i+4].upper() == ' OR ':
                or_pos = i
                break
            if i == 0 and condition_str[i:i+3].upper() == 'OR ':
                or_pos = i
                break
            if i + 3 == len(condition_str) and condition_str[i-1:i+3].upper() == ' OR':
                or_pos = i - 1
                break

    if or_pos >= 0:
        left_str = condition_str[:or_pos].strip()
        right_str = condition_str[or_pos + 4:].strip() if condition_str[or_pos:or_pos+4].upper() == ' OR ' else condition_str[or_pos + 3:].strip()
        left = parse_condition(left_str)
        right = parse_condition(right_str)
        return ('OR', left, right)

    # 再处理 AND
    depth = 0
    and_pos = -1
    for i, ch in enumerate(condition_str):
        if ch == '(':
            depth += 1
        elif ch == ')':
            depth -= 1
        elif depth == 0 and i + 4 <= len(condition_str):
            if condition_str[i:i+5].upper() == ' AND ':
                and_pos = i
                break
            if i == 0 and condition_str[i:i+4].upper() == 'AND ':
                and_pos = i
                break
            if i + 4 == len(condition_str) and condition_str[i-1:i+4].upper() == ' AND':
                and_pos = i - 1
                break

    if and_pos >= 0:
        left_str = condition_str[:and_pos].strip()
        right_str = condition_str[and_pos + 5:].strip() if condition_str[and_pos:and_pos+5].upper() == ' AND ' else condition_str[and_pos + 4:].strip()
        left = parse_condition(left_str)
        right = parse_condition(right_str)
        return ('AND', left, right)

    # 解析单个条件
    for op in ['>=', '<=', '!=', '=', '>', '<']:
        if op in condition_str:
            parts = condition_str.split(op, 1)
            col = parts[0].strip()
            value = parts[1].strip().strip("'\"")

            try:
                if '.' in value:
                    value = float(value)
                else:
                    value = int(value)
            except:
                pass

            return (col, op, value)

    return None


def parse_sql(sql):
    """解析 SQL 语句"""
    query = SQLQuery()
    sql = sql.strip()

    # 1. 解析 SELECT 部分
    select_match = re.match(r'SELECT\s+(.+?)\s+FROM', sql, re.IGNORECASE)
    if not select_match:
        raise ValueError("无法解析 SELECT 子句")

    select_part = select_match.group(1).strip()
    if select_part == '*':
        query.select_columns = ['*']
    else:
        query.select_columns = [col.strip() for col in select_part.split(',')]

    # 2. 解析 FROM 部分
    from_match = re.search(r'FROM\s+(\w+)', sql, re.IGNORECASE)
    if from_match:
        query.table_name = from_match.group(1)

    # 3. 解析 WHERE 部分
    where_match = re.search(r'WHERE\s+(.+?)(?:\s+ORDER\s+BY|$)', sql, re.IGNORECASE)
    if where_match:
        condition_str = where_match.group(1).strip()
        query.where_condition = parse_condition(condition_str)

    # 4. 解析 ORDER BY 部分
    order_match = re.search(r'ORDER\s+BY\s+(\w+)(?:\s+(ASC|DESC))?', sql, re.IGNORECASE)
    if order_match:
        query.order_by = order_match.group(1)
        direction = order_match.group(2)
        if direction and direction.upper() == 'DESC':
            query.order_asc = False

    return query